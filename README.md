# アスキーアート自動生成プログラム

フォントから自動生成したフィルタと畳み込み演算を使用して、写真からアスキーアート（AA）を生成するPythonプログラムです。

## 特徴

- **フォントベースのフィルタ生成**: 任意のフォントから文字フィルタを自動生成
- **畳み込みによる文字選択**: 各位置で全フィルタとの畳み込みを実行し、最も相関が高い文字を選択
- **大きめのフィルタサイズ**: ストライドとフィルタサイズが同じで効率的な処理
- **設定ファイル対応**: `config.json` で文字、フォント、フィルタサイズを簡単に変更可能

## インストール

```bash
pip install -r requirements.txt
```

## 使用方法

### 1. フィルタの生成

まず、フォントから文字フィルタを生成します：

```bash
python generate_filters.py
```

これにより `filters/` フォルダに以下が生成されます：
- `filter_XXXX.npy`: 各文字の畳み込みフィルタ
- `filter_XXXX.png`: フィルタの視覚化画像
- `filter_info.json`: フィルタ情報

### 2. アスキーアートの生成

```bash
python ascii_art_generator.py <画像ファイルパス> [幅]
```

例：
```bash
python ascii_art_generator.py photo.jpg 80
python ascii_art_generator.py sample.png 120
```

## 設定ファイル (config.json)

```json
{
  "characters": " .:-=+*#%@",
  "font_name": "arial.ttf",
  "font_size": 16,
  "filter_size": 16,
  "output_folder": "filters"
}
```

- `characters`: 使用する文字（左から右へ、通常は明るい→暗い）
- `font_name`: フォント名（Windowsの場合は `C:/Windows/Fonts/` から読み込み）
- `font_size`: フォントサイズ
- `filter_size`: フィルタのサイズ（ストライドと同じ）
- `output_folder`: フィルタの出力先フォルダ

## 技術詳細

### アルゴリズム

1. **フィルタ生成**:
   - 指定されたフォントで各文字を `filter_size x filter_size` の画像としてレンダリング
   - 正規化して畳み込みフィルタとして保存

2. **畳み込み処理**:
   - 入力画像をフィルタサイズの倍数にリサイズ
   - ストライド = フィルタサイズで畳み込みを実行
   - 各位置で全フィルタとの正規化相互相関を計算
   - 最も相関が高いフィルタに対応する文字を選択

3. **正規化相互相関**:
   ```
   correlation = Σ(region_norm * kernel_norm)
   ```
   - 画像領域とフィルタを正規化してから内積を計算
   - 明度の影響を受けにくく、形状の類似度を評価

## 出力

- コンソールにアスキーアートを表示
- `ascii_art_output.txt` ファイルに保存
