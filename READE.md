# valo-xp-farm

Valorant の XP 稼ぎを自動化する Windows 用マクロ。
画面キャプチャ + SendInput のみ。メモリ読み取りなし。

## 動作環境
- Windows 10/11
- Python 3.11+
- 1920x1080 / 表示スケール100% / ボーダーレスウィンドウ

## セットアップ
    powershell -ExecutionPolicy Bypass -File setup.ps1
    python tools/make_template.py play 1600 980 200 60
    ...（全テンプレ）

## 実行
    python main.py --dry            # 判定確認
    python main.py --matches 5      # 5試合
    python main.py --minutes 180    # 3時間

## ホットキー
- F12: 停止

## 免責
Riot 非公式。自己責任。
