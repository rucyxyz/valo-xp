# valo-xp-farm

Valorant の XP 稼ぎを自動化する Windows 用マクロ。
画面キャプチャ + SendInput のみ。メモリ読み取りなし。

やることは単純で、画面を 0.12 秒ごとに撮り、UI のテンプレ画像と照合して
`PLAY → モード選択 → キュー → 受諾 → 試合 → 試合終了 → PLAY` を
クリックで往復させ、試合中はランダム入力で放置判定を回避するだけ。

## 動作環境

- Windows 10/11
- Python 3.11 以上
- 1920x1080 固定 / 表示スケール 100% / ボーダーレスウィンドウ
- PowerShell は管理者として起動

座標はすべて 1920x1080 前提でハードコードされています。フルスクリーン排他・スケール変更・別解像度ではズレます。

## セットアップ

```powershell
git clone https://github.com/rucyxyz/valo-xp
cd valo-xp
powershell -ExecutionPolicy Bypass -File setup.ps1
.\.venv\Scripts\Activate.ps1
```

`setup.ps1` がやること: `.venv` 作成 → `requirements.txt` の依存インストール → `templates/` と `dump/` 作成。

以降のコマンドは**必ずリポジトリ直下**から実行します。相対 import のため、別ディレクトリから叩くと `ModuleNotFoundError: No module named 'config'` になります。

## コマンド一覧（何をするか）

| コマンド | 具体的な動作 | 得られるもの |
|---|---|---|
| `powershell -File setup.ps1` | venv 作成、依存導入、フォルダ作成 | 実行環境 |
| `python -m tools.mk home` | 画面を1枚撮り、cv2 ウィンドウでドラッグ選択させる | `templates/play.png` |
| `python -m tools.mk party` | 同上（モード選択画面用） | `mode_spike.png`, `queue.png` |
| `python -m tools.mk accept` | 同上（受諾ポップアップ用） | `accept.png` |
| `python -m tools.mk end` | 同上（試合終了画面用） | `continue.png` |
| `python -m tools.probe` | 画面を撮り、既存テンプレ全枚の一致スコアを表示、`dump/` に保存 | 座標と閾値が正しいかの判定 |
| `python main.py --dry` | 検出と状態遷移だけ回す。ゲームへは入力しない | 動作確認 |
| `python main.py --matches 5` | 実際にクリック・キー入力して5試合消化 | XP |
| `python main.py --minutes 180` | 同、180分で終了 | XP |
| `python main.py --aim` | エイムアシスト有効 | 敵の黄色アウトラインへ簡易追従 |

## テンプレートの作成

テンプレ画像はリポジトリに含まれていません。自分の UI から切り抜いて `templates/` に用意します。

対象の画面を表示した状態で:

```powershell
python -m tools.mk party
```

`make: party` というウィンドウが開くので、対象をドラッグで囲んで Enter。`c` で撮り直し、Esc で中断。撮影直後に平坦チェックが走り、単色すぎる切り抜きは警告されます。

必要なテンプレは以下です。**太字の5枚が必須**、残り2枚はスパイクラッシュでは出現しないため任意。

| 名前 | 画面 | 撮る対象 |
|---|---|---|
| **`play`** | ホーム | PLAY ボタン |
| **`mode_spike`** | モード選択 | 左側の「SPIKE RUSH」文字 |
| **`queue`** | モード選択 | 「FIND MATCH」文字 |
| **`accept`** | キュー中 | 受諾ボタン |
| **`continue`** | 試合終了後 | 続行 / 次へボタン |
| `agent` | エージェント選択 | 選択要素（任意） |
| `lockin` | エージェント選択 | ロックイン（任意） |

### 撮り方のコツ

- ボタンの地色ではなく**文字を撮る**。赤い矩形同士は衝突しやすい。
- モード選択の中央にある大きなアートカードは、モードやローテーションで絵が変わるので使わない。左のテキスト側を使う。
- カード内のマップサムネも避ける。
- 背景が動く場所を撮らない。

座標が既に分かっている場合は座標指定もできます（`名前 x y 幅 高さ`）。

```powershell
python -m tools.make_template mode_spike 45 395 200 50
```

### テンプレの役割

各テンプレは状態機械の遷移条件そのものです。

- `play` を検出 → `SYNC` から `MENU` へ
- `MENU` で `play` を検出してクリック → `MODE` へ
- `mode_spike` を検出してクリック → `QUEUE` へ
- `queue` を検出してクリック → `ACCEPT` へ
- `accept` を検出してクリック → `AGENT` へ
- `lockin` を検出してクリック → `LOADING` へ
- `LOADING` で25秒経過 → `MATCH`（試合中扱い、放置回避入力開始）
- `MATCH` で `T_END` 秒経過 → `esc` で離脱
- `continue` を検出 → 1試合カウントしてクリック

つまり**テンプレが1枚欠けると、その遷移だけが起きなくなり、タイムアウトまで `esc` を送るだけ**になります。全部揃うまで `main.py` は回りません。

## 検証

メインメニューを表示した状態で:

```powershell
python -m tools.probe
```

各テンプレの `score=` が `TEMPLATE_THRESH`（既定 0.82）以上なら★が付き、`dump/annotated.png` に赤枠が描かれます。★が付かないテンプレは撮り直してください。

続いてドライラン。ゲームへは一切入力されません。

```powershell
python main.py --dry
```

コンソールに `受諾` / `ロック` などのログが流れ、状態遷移が回れば成功です。`[dry] jiggle` は試合中の放置回避入力の代わりに出るログです。

## 実行

```powershell
python main.py --matches 5
```

開始前に Valorant のウィンドウをアクティブにしてください。

## 停止

- `Ctrl + Alt + Q`
- コンソールで `Ctrl + C`

## 設定（`config.py`）

| キー | 既定 | 説明 |
|---|---|---|
| `MODE` | `spike` | 使用モード。`mode_<MODE>` テンプレが必要 |
| `TEMPLATE_THRESH` | `0.82` | 一致閾値。誤検知するなら 0.88〜0.90 へ |
| `T_END` | `200` | 試合中のタイムアウト秒。ここで `esc` を押して離脱 |
| `AFK_MIN` / `AFK_MAX` | `6.0` / `11.0` | 放置回避入力の間隔秒 |
| `AIM_SENS` | `0.10` | エイムアシストの移動量係数 |
| `ENEMY_HSV_LO` / `HI` | 黄色域 | 敵アウトラインの色。色設定を変えたら要調整 |

## 既知の制限

- 試合中の進行は**タイマー依存**。ロード開始から25秒で試合中と判定し、`T_END` 秒後に抜けます。スパイクラッシュ専用の想定で、アンレート等に使う場合は `T_END` の調整が必要です。
- 勝敗は判定しません。`continue` を検出した時点で1試合としてカウントします。
- マルチモニタでは常にプライマリモニタをキャプチャします。
- `keyboard.send("esc")` はフォーカス依存。ゲームが非アクティブだと別ウィンドウに飛びます。

## トラブルシューティング

**`ModuleNotFoundError: No module named 'config'`**
リポジトリ直下から実行していない。`cd` してから `python main.py` / `python -m tools.probe`。

**`mk.py` でウィンドウが開かない**
`opencv-python` の導入漏れ。`pip install -r requirements.txt` をやり直す。

**クリックが効かない**
PowerShell を管理者として起動。ゲームがボーダーレスウィンドウで、表示スケールが 100% であることを確認。

**誤検知して勝手に進む**
`TEMPLATE_THRESH` を上げる。駄目なら該当テンプレを撮り直す（文字・アイコンを含める）。

**止まらない**
`Ctrl + Alt + Q`、またはコンソールで `Ctrl + C`。

**座標がズレる**
解像度・スケール・ウィンドウモードを確認。`python -m tools.probe` の `dump/frame.png` と実際の画面を見比べる。

## 免責

Riot 非公式。利用は自己責任で。
