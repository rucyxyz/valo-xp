# valo-xp-farm

Valorantのスパイクラッシュを自動周回してXPを稼ぐためのマクロです。
画面キャプチャとマウス・キーボード操作のみを使用し、メモリの読み取りは行いません。

## 動作環境
- Windows 10/11
- Python 3.11 以上
- 1920x1080 固定 / 表示スケール 100% / ボーダーレスウィンドウ
- PowerShell は管理者として起動

※ 座標はすべて 1920x1080 前提でハードコードされています。フルスクリーン排他・スケール変更・別解像度ではズレます。

## セットアップ
```powershell
git clone https://github.com/rucyxyz/valo-xp
cd valo-xp
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
