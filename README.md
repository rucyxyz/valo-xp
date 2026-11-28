# valo-xp-farm
Valorantのスパイクラッシュを自動周回してXPを稼ぐためのマクロです。
画面キャプチャとマウス・キーボード操作のみを使用し、メモリの読み取りは行いません。

## 動作環境
- Windows 10/11
- Python 3.11 以上
- 1920x1080 固定 / 表示スケール 100% / ボーダーレスウィンドウ
- PowerShell は管理者として起動

## セットアップ
```powershell
git clone https://github.com/rucyxyz/valo-xp
cd valo-xp
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## テンプレートの準備
- templates/ フォルダに以下の画像が必要です。
- play.png (必須): ホーム画面の PLAY ボタン。
- mode_spike.png (必須): モード選択画面の「SPIKE RUSH」文字。
- queue.png (必須): モード選択画面の「FIND MATCH」文字。
- continue.png (必須): 試合終了後の「PLAY AGAIN」などのボタン。
- agent.png (任意): エージェント選択画面の選択要素。
- lockin.png (任意): エージェント選択画面の「LOCK IN」ボタン。
