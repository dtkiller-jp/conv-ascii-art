import numpy as np
from PIL import Image
import sys
import os
import json

class AsciiArtGenerator:
    """畳み込みを使用して画像をアスキーアートに変換するクラス"""
    
    def __init__(self, filter_folder='filters', width=100):
        """
        Args:
            filter_folder: フィルタが保存されているフォルダ
            width: 出力するアスキーアートの幅（文字数）
        """
        self.filter_folder = filter_folder
        self.width = width
        self.filters = []
        self.characters = []
        self.filter_size = 0
        self.load_filters()
    
    def load_filters(self):
        """フィルタを読み込む"""
        info_path = os.path.join(self.filter_folder, 'filter_info.json')
        
        if not os.path.exists(info_path):
            print(f"エラー: フィルタ情報ファイル '{info_path}' が見つかりません。")
            print("先に 'python generate_filters.py' を実行してフィルタを生成してください。")
            sys.exit(1)
        
        # フィルタ情報を読み込む
        with open(info_path, 'r', encoding='utf-8') as f:
            info = json.load(f)
        
        self.filter_size = info['filter_size']
        
        # 各フィルタを読み込む
        for filter_info in info['filters']:
            filter_path = os.path.join(self.filter_folder, filter_info['filename'])
            filter_array = np.load(filter_path)
            self.filters.append(filter_array)
            self.characters.append(filter_info['character'])
        
        print(f"フィルタを読み込みました: {len(self.filters)} 個")
        print(f"フィルタサイズ: {self.filter_size}x{self.filter_size}")
        print(f"使用文字: {''.join(self.characters)}")
    
    def load_image(self, image_path):
        """画像を読み込む"""
        try:
            img = Image.open(image_path)
            return img
        except Exception as e:
            print(f"画像の読み込みエラー: {e}")
            sys.exit(1)
    
    def resize_image(self, img):
        """アスペクト比を保ちながら画像をリサイズ（フィルタサイズの倍数に）"""
        width, height = img.size
        aspect_ratio = height / width
        
        # 出力する文字数
        new_width = self.width * self.filter_size
        new_height = int(new_width * aspect_ratio)
        
        resized_img = img.resize((new_width, new_height))
        return resized_img
    
    def apply_convolution_stride(self, img_array, kernel, stride):
        """ストライド付き畳み込み演算を適用"""
        kernel_size = kernel.shape[0]
        h, w = img_array.shape
        
        # 出力サイズを計算
        out_h = (h - kernel_size) // stride + 1
        out_w = (w - kernel_size) // stride + 1
        
        # 出力配列
        output = np.zeros((out_h, out_w), dtype=np.float32)
        
        # 畳み込み演算（ストライド適用）
        for i in range(out_h):
            for j in range(out_w):
                y = i * stride
                x = j * stride
                region = img_array[y:y+kernel_size, x:x+kernel_size]
                
                # 領域とカーネルのサイズが一致することを確認
                if region.shape == kernel.shape:
                    # 正規化相互相関を計算
                    region_norm = region / (np.linalg.norm(region) + 1e-8)
                    kernel_norm = kernel / (np.linalg.norm(kernel) + 1e-8)
                    output[i, j] = np.sum(region_norm * kernel_norm)
        
        return output

    def apply_edge_detection(self, img_array):
        """エッジ検出を適用（Sobelフィルタ）"""
        # Sobelフィルタ
        sobel_x = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], dtype=np.float32)
        sobel_y = np.array([[-1, -2, -1], [0, 0, 0], [1, 2, 1]], dtype=np.float32)
        
        h, w = img_array.shape
        edge_x = np.zeros_like(img_array)
        edge_y = np.zeros_like(img_array)
        
        # エッジ検出
        for i in range(1, h - 1):
            for j in range(1, w - 1):
                region = img_array[i - 1 : i + 2, j - 1 : j + 2]
                edge_x[i, j] = np.sum(region * sobel_x)
                edge_y[i, j] = np.sum(region * sobel_y)
        
        # エッジの強度
        edge_magnitude = np.sqrt(edge_x**2 + edge_y**2)
        
        # 正規化
        if edge_magnitude.max() > 0:
            edge_magnitude = edge_magnitude / edge_magnitude.max()
        
        return edge_magnitude
    
    def process_image(self, img):
        """画像を処理してエッジのみを抽出（0 or 1）"""
        # グレースケールに変換
        gray_img = img.convert("L")
        img_array = np.array(gray_img, dtype=np.float32)
        
        # エッジ検出
        edges = self.apply_edge_detection(img_array)
        
        # エッジの閾値処理（強いエッジのみ残す）
        edge_threshold = 0.15  # エッジ強度の閾値
        binary_edges = (edges > edge_threshold).astype(np.float32)
        
        print(f"エッジ閾値: {edge_threshold}")
        print(f"エッジピクセル数: {np.sum(binary_edges)}")
        
        return binary_edges
    

    
    def find_best_character(self, img_array):
        """各位置で最適な文字を畳み込みで決定"""
        stride = self.filter_size
        h, w = img_array.shape
        
        # 出力サイズを計算
        out_h = (h - self.filter_size) // stride + 1
        out_w = (w - self.filter_size) // stride + 1
        
        # 各文字の畳み込み結果を保存
        char_map = np.zeros((out_h, out_w), dtype=int)
        
        print(f"畳み込み処理中... 出力サイズ: {out_h}x{out_w}")
        
        # 各位置で全フィルタとの畳み込みを計算
        for i in range(out_h):
            if i % 10 == 0:
                print(f"  進捗: {i}/{out_h} 行")
            
            for j in range(out_w):
                y = i * stride
                x = j * stride
                region = img_array[y : y + self.filter_size, x : x + self.filter_size]
                
                # 領域のサイズが正しいことを確認
                if region.shape != (self.filter_size, self.filter_size):
                    continue
                
                # 各フィルタとの類似度を計算
                min_error = float("inf")
                best_char_idx = 0
                
                for char_idx, filter_kernel in enumerate(self.filters):
                    # 平均二乗誤差（MSE）を計算（小さいほど類似）
                    mse = np.mean((region - filter_kernel) ** 2)
                    
                    if mse < min_error:
                        min_error = mse
                        best_char_idx = char_idx
                
                char_map[i, j] = best_char_idx
        
        return char_map
    
    def map_to_ascii(self, char_map):
        """文字インデックスマップをアスキー文字列に変換"""
        ascii_art = []
        for row in char_map:
            ascii_row = ''.join([self.characters[idx] for idx in row])
            ascii_art.append(ascii_row)
        
        return '\n'.join(ascii_art)
    
    def generate(self, image_path):
        """画像からアスキーアートを生成"""
        print(f"\n画像を処理中: {image_path}")
        
        # 画像を読み込み
        img = self.load_image(image_path)
        print(f"元の画像サイズ: {img.size}")
        
        # リサイズ
        img = self.resize_image(img)
        print(f"リサイズ後: {img.size}")
        
        # グレースケール化
        img_array = self.process_image(img)
        
        # 畳み込みで最適な文字を決定
        char_map = self.find_best_character(img_array)
        
        # アスキーアートに変換
        ascii_art = self.map_to_ascii(char_map)
        
        return ascii_art


def main():
    """メイン関数"""
    if len(sys.argv) < 2:
        print("使用方法: python ascii_art_generator.py <画像ファイルパス> [幅] [フィルタフォルダ]")
        print("例: python ascii_art_generator.py photo.jpg 80")
        print("例: python ascii_art_generator.py photo.jpg 100 filters")
        sys.exit(1)
    
    image_path = sys.argv[1]
    width = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 100
    filter_folder = sys.argv[3] if len(sys.argv) > 3 else 'filters'
    
    # アスキーアート生成
    generator = AsciiArtGenerator(filter_folder=filter_folder, width=width)
    ascii_art = generator.generate(image_path)
    
    # 結果を表示
    print("\n=== 生成されたアスキーアート ===\n")
    print(ascii_art)
    
    # ファイルに保存
    output_file = 'ascii_art_output.txt'
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(ascii_art)
    print(f"\n結果を {output_file} に保存しました。")


if __name__ == "__main__":
    main()
