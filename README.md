# valo-xp-farm

Valorant の XP 稼ぎを自動化する Windows 用マクロ。
画面キャプチャ + SendInput のみ。メモリ読み取りなし。

## 動作環境

- Windows 10/11
- Python 3.11 以上
- 解像度 1920x1080 固定 / 表示スケール 100% / ボーダーレスウィンドウ

座標はすべて 1920x1080 前提でハードコードされています。フルスクリーン排他・スケール変更・別解像度ではズレます。

## セットアップ

```powershell
git clone https://github.com/rucyxyz/valo-xp
cd valo-xp
powershell -ExecutionPolicy Bypass -File setup.ps1
.\.venv\Scripts\Activate.ps1
```

`setup.ps1` は venv 作成 → 依存インストール → `templates` / `dump` 作成を行います。

以降のコマンドは**必ずリポジトリ直下**から実行してください。`config.py` などを相対 import しているため、別ディレクトリから叩くと `ModuleNotFoundError: No module named 'config'` になります。

## テンプレートの作成（必須）

リポジトリにテンプレ画像は含まれていません。自分のUIから切り抜いて `templates/` に用意する必要があります。

まず現在の画面をダンプして座標を測ります。

```powershell
python -m tools.probe
```

`dump/frame.png` が出力されるので、画像ビューアで開いて各UIの左上座標と幅・高さを読み取ってください。

必要なテンプレートは以下で全部です。

| 名前 | 撮る対象 |
|---|---|
| `play` | メインメニューの PLAY ボタン |
| `mode_spike` | モード選択のスパイクラッシュカード（`config.MODE` と一致させる） |
| `queue` | モード選択画面のキュー開始ボタン |
| `accept` | マッチ受諾のポップアップ |
| `agent` | エージェント選択画面でクリックする要素 |
| `lockin` | ロックイン確定ボタン |
| `continue` | 試合終了後の続行 / 次へボタン |

`mode_tdm` / `mode_dm` を使う場合は `config.py` の `MODE` を書き換え、そのカードも撮ってください。

撮影は対象を画面に出した状態で実行します。引数は `名前 x y 幅 高さ`。

```powershell
python -m tools.make_template play 1600 980 200 60
python -m tools.make_template mode_spike 700 300 400 500
# ... 全テンプレ分
```

3秒後に撮影されます。撮影範囲は背景が変動しない部分を選び、**文字やアイコンを含めて**撮ること。単色の矩形だけだとスコアが全画面で 1.0 付近になり誤検知します。平坦すぎる場合は警告が出ます。

## 判定の確認

メインメニューを表示した状態で:

```powershell
python -m tools.probe
```

各テンプレの `score=` が `TEMPLATE_THRESH`（既定 0.82）以上なら★が付き、`dump/annotated.png` に赤枠が描かれます。★が付かないテンプレは撮り直してください。

次にドライラン。ゲーム側へは一切入力されません。

```powershell
python main.py --dry
```

コンソールに `受諾` / `ロック` などのログが流れ、状態遷移が回れば成功です。

## 実行

```powershell
python main.py --matches 5      # 5試合で終了
python main.py --minutes 180    # 180分で終了
python main.py                  # 無制限
python main.py --aim            # エイムアシスト ON
```

開始前に Valorant のウィンドウをアクティブにしてください。

## 停止

- `Ctrl + Alt + Q`
- コンソールで `Ctrl + C`

## 設定（`config.py`）

| キー | 既定 | 説明 |
|---|---|---|
| `MODE` | `spike` | 使用モード。`mode_<MODE>` テンプレが必要 |
| `TEMPLATE_THRESH` | `0.82` | マッチ閾値。誤検知するなら 0.88〜0.90 へ |
| `T_END` | `200` | 試合中のタイムアウト秒。ここで `esc` を押して離脱 |
| `AFK_MIN` / `AFK_MAX` | `6.0` / `11.0` | 放置回避入力の間隔秒 |
| `AIM_SENS` | `0.10` | エイムアシストの移動量係数 |
| `ENEMY_HSV_LO` / `HI` | 黄色域 | 敵アウトラインの色。色設定を変えたら要調整 |

## 既知の制限

- 試合中の進行は**タイマー依存**。ロード開始から25秒で「試合中」と判定し、`T_END` 秒後に抜けます。スパイクラッシュ専用の想定で、アンレート等に使う場合は `T_END` の調整が必要です。
- 勝敗は判定しません。`continue` テンプレを検出した時点で1試合としてカウントします。
- テンプレが1つでも欠けると、対応する状態はタイムアウトまで `esc` を送るだけになります。
- `keyboard.send("esc")` はフォーカス依存。ゲームが非アクティブだと別ウィンドウに飛びます。
- マルチモニタ環境では常にプライマリモニタをキャプチャします。

## トラブルシューティング

**`ModuleNotFoundError: No module named 'config'`**
リポジトリ直下から実行していない。`cd` してから `python main.py` / `python -m tools.probe`。

**クリックが効かない**
PowerShell を管理者として起動する。ゲームがボーダーレスウィンドウで、表示スケールが 100% であることを確認。

**誤検知して勝手に進む**
`TEMPLATE_THRESH` を上げる。それでも駄目なら該当テンプレを撮り直す（文字・アイコンを含める）。

**止まらない**
`Ctrl + Alt + Q`、またはコンソールで `Ctrl + C`。

**撮影したテンプレの座標がズレる**
解像度・スケール・ウィンドウモードを確認。`python -m tools.probe` の `dump/frame.png` と実際の画面を見比べる。

## 免責

Riot 非公式。利用は自己責任で。
