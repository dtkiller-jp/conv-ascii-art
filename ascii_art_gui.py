import tkinter as tk
from tkinter import filedialog, scrolledtext, messagebox
import threading
import sys
import os
from PIL import Image, ImageTk
from ascii_art_generator import AsciiArtGenerator

class AsciiArtGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ASCII Art Generator")
        self.root.geometry("800x600")
        
        self.selected_file = None
        self.ascii_result = ""
        self.preview_image = None
        
        self.create_widgets()
        
    def create_widgets(self):
        # File selection frame
        file_frame = tk.Frame(self.root, padx=10, pady=10)
        file_frame.pack(fill=tk.X)
        
        self.file_label = tk.Label(file_frame, text="No file selected", 
                                   anchor=tk.W, relief=tk.SUNKEN, padx=5)
        self.file_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        self.select_btn = tk.Button(file_frame, text="Select File", 
                                    command=self.select_file, width=15)
        self.select_btn.pack(side=tk.LEFT)
        
        # Settings frame
        settings_frame = tk.Frame(self.root, padx=10, pady=5)
        settings_frame.pack(fill=tk.X)
        
        tk.Label(settings_frame, text="Width:").pack(side=tk.LEFT)
        self.width_entry = tk.Entry(settings_frame, width=10)
        self.width_entry.insert(0, "100")
        self.width_entry.pack(side=tk.LEFT, padx=5)
        
        # Button frame
        button_frame = tk.Frame(self.root, padx=10, pady=5)
        button_frame.pack(fill=tk.X)
        
        self.convert_btn = tk.Button(button_frame, text="Convert", 
                                     command=self.convert, width=15, 
                                     bg="#4CAF50", fg="white", font=("Arial", 10, "bold"))
        self.convert_btn.pack(side=tk.LEFT, padx=5)
        
        self.copy_btn = tk.Button(button_frame, text="Copy", 
                                 command=self.copy_result, width=15,
                                 state=tk.DISABLED)
        self.copy_btn.pack(side=tk.LEFT, padx=5)
        
        self.save_btn = tk.Button(button_frame, text="Save", 
                                 command=self.save_result, width=15,
                                 state=tk.DISABLED)
        self.save_btn.pack(side=tk.LEFT, padx=5)
        
        # Main content area
        content_frame = tk.Frame(self.root, padx=10, pady=5)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Preview area
        self.preview_frame = tk.Frame(content_frame)
        self.preview_frame.pack(fill=tk.BOTH, expand=True)
        
        self.preview_label = tk.Label(self.preview_frame, text="Select an image", 
                                      bg="lightgray", font=("Arial", 12))
        self.preview_label.pack(fill=tk.BOTH, expand=True)
        
        # Log area
        self.log_frame = tk.Frame(content_frame)
        
        tk.Label(self.log_frame, text="Log:", anchor=tk.W).pack(fill=tk.X)
        
        self.log_text = scrolledtext.ScrolledText(self.log_frame, height=10, 
                                                  font=("Consolas", 9))
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # Result area
        self.result_frame = tk.Frame(content_frame)
        
        tk.Label(self.result_frame, text="Result:", anchor=tk.W).pack(fill=tk.X)
        
        self.result_text = scrolledtext.ScrolledText(self.result_frame, 
                                                     font=("Courier New", 7),
                                                     wrap=tk.NONE)
        self.result_text.pack(fill=tk.BOTH, expand=True)
        
    def select_file(self):
        """Open file selection dialog"""
        filename = filedialog.askopenfilename(
            title="Select Image File",
            filetypes=[
                ("Image Files", "*.jpg *.jpeg *.png *.bmp *.gif"),
                ("All Files", "*.*")
            ]
        )
        
        if filename:
            self.selected_file = filename
            self.file_label.config(text=filename)
            self.show_preview(filename)
    
    def show_preview(self, filename):
        """Display image preview"""
        try:
            # Hide log and result, show preview
            self.log_frame.pack_forget()
            self.result_frame.pack_forget()
            self.preview_frame.pack(fill=tk.BOTH, expand=True)
            
            # Load image
            img = Image.open(filename)
            
            # Resize to fit preview
            preview_width = 600
            preview_height = 400
            img.thumbnail((preview_width, preview_height), Image.Resampling.LANCZOS)
            
            # Convert to Tkinter image
            self.preview_image = ImageTk.PhotoImage(img)
            
            # Display preview
            self.preview_label.config(image=self.preview_image, text="", bg="white")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load image:\n{str(e)}")
    
    def log(self, message):
        """Add log message"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def convert(self):
        """Execute conversion"""
        if not self.selected_file:
            messagebox.showwarning("Warning", "Please select a file")
            return
        
        try:
            width = int(self.width_entry.get())
            if width <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Width must be a positive integer")
            return
        
        # Disable buttons
        self.convert_btn.config(state=tk.DISABLED)
        self.select_btn.config(state=tk.DISABLED)
        self.copy_btn.config(state=tk.DISABLED)
        self.save_btn.config(state=tk.DISABLED)
        
        # Hide preview, show log and result
        self.preview_frame.pack_forget()
        self.log_frame.pack(fill=tk.X, pady=(0, 10))
        self.result_frame.pack(fill=tk.BOTH, expand=True)
        
        # Clear log and result
        self.log_text.delete(1.0, tk.END)
        self.result_text.delete(1.0, tk.END)
        
        # Run conversion in separate thread
        thread = threading.Thread(target=self.run_conversion, args=(width,))
        thread.daemon = True
        thread.start()
    
    def run_conversion(self, width):
        """Run conversion (separate thread)"""
        try:
            self.log("Starting conversion...")
            self.log(f"Image: {os.path.basename(self.selected_file)}")
            self.log(f"Width: {width} characters")
            self.log("")
            
            # Capture stdout
            original_stdout = sys.stdout
            
            class LogCapture:
                def __init__(self, gui):
                    self.gui = gui
                    
                def write(self, message):
                    if message.strip():
                        self.gui.log(message.rstrip())
                    original_stdout.write(message)
                    
                def flush(self):
                    pass
            
            sys.stdout = LogCapture(self)
            
            # Generate ASCII art
            generator = AsciiArtGenerator(filter_folder='filters', width=width)
            self.ascii_result = generator.generate(self.selected_file)
            
            # Restore stdout
            sys.stdout = original_stdout
            
            # Hide log, show only result
            self.log_frame.pack_forget()
            
            # Display result
            self.result_text.insert(tk.END, self.ascii_result)
            
            # Enable buttons
            self.copy_btn.config(state=tk.NORMAL)
            self.save_btn.config(state=tk.NORMAL)
            
        except Exception as e:
            self.log(f"Error occurred: {str(e)}")
            messagebox.showerror("Error", f"Error during conversion:\n{str(e)}")
        
        finally:
            # Enable buttons
            self.convert_btn.config(state=tk.NORMAL)
            self.select_btn.config(state=tk.NORMAL)
    
    def copy_result(self):
        """Copy result to clipboard"""
        if self.ascii_result:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.ascii_result)
            messagebox.showinfo("Done", "Copied to clipboard")
    
    def save_result(self):
        """Save result to file"""
        if not self.ascii_result:
            return
        
        filename = filedialog.asksaveasfilename(
            title="Save As",
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(self.ascii_result)
                messagebox.showinfo("Done", "File saved successfully")
            except Exception as e:
                messagebox.showerror("Error", f"Error saving file:\n{str(e)}")


def main():
    root = tk.Tk()
    app = AsciiArtGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
