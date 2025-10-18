import json
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import sys

class FilterGenerator:
    """フォントから畳み込みフィルタを自動生成するクラス"""
    
    def __init__(self, config_path='config.json'):
        """設定ファイルを読み込む"""
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        self.characters = self.config['characters']
        self.font_name = self.config['font_name']
        self.font_size = self.config['font_size']
        self.filter_size = self.config['filter_size']
        self.output_folder = self.config['output_folder']
        
        # 出力フォルダを作成
        os.makedirs(self.output_folder, exist_ok=True)
    
    def load_font(self):
        """フォントを読み込む"""
        try:
            # システムフォントを試す
            font = ImageFont.truetype(self.font_name, self.font_size)
            return font
        except:
            try:
                # Windowsの標準フォントパス
                font_path = f"C:/Windows/Fonts/{self.font_name}"
                font = ImageFont.truetype(font_path, self.font_size)
                return font
            except:
                try:
                    # デフォルトフォント
                    font = ImageFont.load_default()
                    print("警告: 指定されたフォントが見つかりません。デフォルトフォントを使用します。")
                    return font
                except:
                    print("エラー: フォントの読み込みに失敗しました。")
                    sys.exit(1)
    
    def render_character(self, char, font):
        """文字を画像としてレンダリング"""
        # 文字を描画するための画像を作成
        img = Image.new('L', (self.filter_size, self.filter_size), color=0)
        draw = ImageDraw.Draw(img)
        
        # 文字のバウンディングボックスを取得
        bbox = draw.textbbox((0, 0), char, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # 中央に配置
        x = (self.filter_size - text_width) // 2 - bbox[0]
        y = (self.filter_size - text_height) // 2 - bbox[1]
        
        # 文字を描画
        draw.text((x, y), char, fill=255, font=font)
        
        return img
    
    def create_filter(self, char, font):
        """文字からフィルタ（カーネル）を生成（二値化）"""
        # 文字を画像としてレンダリング
        img = self.render_character(char, font)
        
        # numpy配列に変換
        filter_array = np.array(img, dtype=np.float32)
        
        # 二値化（閾値128で0 or 1に）
        filter_array = (filter_array > 128).astype(np.float32)
        
        return filter_array

    def save_filter(self, filter_array, char):
        """フィルタを保存"""
        # 文字をファイル名に使用（特殊文字対応）
        char_code = ord(char)
        filename = f"filter_{char_code:04d}.npy"
        filepath = os.path.join(self.output_folder, filename)
        
        # numpy配列として保存
        np.save(filepath, filter_array)
        
        # 視覚化用の画像も保存
        img_array = (filter_array * 255).astype(np.uint8)
        img = Image.fromarray(img_array)
        img_filename = f"filter_{char_code:04d}.png"
        img_filepath = os.path.join(self.output_folder, img_filename)
        img.save(img_filepath)
        
        return filepath
    
    def generate_all_filters(self):
        """すべての文字のフィルタを生成"""
        font = self.load_font()
        
        print(f"フィルタサイズ: {self.filter_size}x{self.filter_size}")
        print(f"文字数: {len(self.characters)}")
        print(f"出力フォルダ: {self.output_folder}")
        print("\nフィルタを生成中...")
        
        filter_info = []
        
        for i, char in enumerate(self.characters):
            # フィルタを生成
            filter_array = self.create_filter(char, font)
            
            # 保存
            filepath = self.save_filter(filter_array, char)
            
            char_code = ord(char)
            filter_info.append({
                'character': char,
                'char_code': char_code,
                'filename': f"filter_{char_code:04d}.npy"
            })
            
            print(f"  [{i+1}/{len(self.characters)}] '{char}' (code: {char_code}) -> {filepath}")
        
        # フィルタ情報をJSONとして保存
        info_path = os.path.join(self.output_folder, 'filter_info.json')
        with open(info_path, 'w', encoding='utf-8') as f:
            json.dump({
                'filter_size': self.filter_size,
                'characters': self.characters,
                'filters': filter_info
            }, f, indent=2, ensure_ascii=False)
        
        print(f"\n完了！ {len(filter_info)} 個のフィルタを生成しました。")
        print(f"フィルタ情報: {info_path}")
        
        return filter_info


def main():
    """メイン関数"""
    config_path = sys.argv[1] if len(sys.argv) > 1 else 'config.json'
    
    if not os.path.exists(config_path):
        print(f"エラー: 設定ファイル '{config_path}' が見つかりません。")
        sys.exit(1)
    
    generator = FilterGenerator(config_path)
    generator.generate_all_filters()


if __name__ == "__main__":
    main()
