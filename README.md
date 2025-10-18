# ASCII Art Generator

A Python program that generates ASCII art from images using convolution with automatically generated character filters from fonts.

## Features

- **Font-based filter generation**: Automatically generates character filters from any font
- **Convolution-based character selection**: Performs convolution with all filters at each position and selects the character with the highest correlation
- **Efficient processing**: Uses filter size equal to stride for optimal performance
- **Configuration file support**: Easily customize characters, fonts, and filter sizes via `config.json`
- **GUI Application**: User-friendly interface with image preview, real-time logs, and copy/save functionality

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### 1. Generate Filters

First, generate character filters from a font:

```bash
python generate_filters.py
```

This creates the following in the `filters/` folder:
- `filter_XXXX.npy`: Convolution filter for each character
- `filter_XXXX.png`: Visualization image of the filter
- `filter_info.json`: Filter metadata

### 2. Generate ASCII Art

#### GUI Application (Recommended)

```bash
python ascii_art_gui.py
```

Features:
- Select image file with file browser
- Preview selected image
- Set output width
- Real-time conversion logs
- Copy result to clipboard
- Save result to text file

#### Command Line

```bash
python ascii_art_generator.py <image_file_path> [width]
```

Examples:
```bash
python ascii_art_generator.py photo.jpg 80
python ascii_art_generator.py sample.png 120
```

## Configuration File (config.json)

```json
{
  "characters": " .:-=+*#%@",
  "font_name": "arial.ttf",
  "font_size": 16,
  "filter_size": 16,
  "output_folder": "filters"
}
```

- `characters`: Characters to use (left to right, typically light → dark)
- `font_name`: Font name (loaded from `C:/Windows/Fonts/` on Windows)
- `font_size`: Font size
- `filter_size`: Filter size (same as stride)
- `output_folder`: Output folder for filters

## Technical Details

### Algorithm

1. **Filter Generation**:
   - Renders each character as a `filter_size x filter_size` image using the specified font
   - Normalizes and saves as convolution filters

2. **Convolution Processing**:
   - Resizes input image to multiples of filter size
   - Performs convolution with stride = filter size
   - Calculates normalized cross-correlation with all filters at each position
   - Selects the character corresponding to the filter with highest correlation

3. **Normalized Cross-Correlation**:
   ```
   correlation = Σ(region_norm * kernel_norm)
   ```
   - Normalizes image region and filter before computing dot product
   - Evaluates shape similarity, less affected by brightness

## Output

- Displays ASCII art in console (CLI mode)
- Saves to `ascii_art_output.txt` file (CLI mode)
- Copy to clipboard or save via GUI (GUI mode)
