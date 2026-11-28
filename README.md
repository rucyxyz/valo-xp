# valo-xp-farm
Valorant のスパイクラッシュを自動で周回してXPを稼ぐためのマクロです。

## 動作環境
- Windows 10/11
- Python 3.11 以上
- PowerShell は管理者として起動

## セットアップ
```powershell
git clone https://github.com/rucyxyz/valo-xp
cd valo-xp
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

## 必須テンプレート
- queue.png: ホーム画面の「FIND MATCH」ボタン
- lockin.png: エージェント選択画面の「LOCK IN」ボタン
- continue.png: 試合終了後の「PLAY AGAIN」などのボタン
- agent1.png 〜 agent9.png: エージェントのアイコン（最大9枚）

## 例
- python main.py grab queue
- python main.py grab agent1
- python main.py grab agent2
- python main.py grab lockin
- python main.py grab continue

## 検証
- python main.py probe
各テンプレートの score= が 0.82 以上なら ★ が付きます。★が付かないテンプレートは撮り直してください。

## 実行
モードをスパイクラッシュにして、以下を実行します。
- python main.py --matches 1

## 停止
Ctrl + Alt + Q
コンソールで Ctrl + C
