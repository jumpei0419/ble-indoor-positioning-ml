# 機械学習及びダミービーコンを用いたフィンガープリント方式による屋内位置測定システム

BLEビーコンと機械学習を用いたフィンガープリント方式の屋内位置測位システムです。中小企業の製造現場における物品の位置検出精度の向上を目的として、茨城工業高等専門学校の卒業研究で開発・評価しました。

## 概要

3m × 3mのエリアを1m四方の9区画（3 × 3グリッド）に分割し、四隅に受信機を配置します。位置を推定したいターゲット端末のBLE信号の受信強度（RSSI）を4台の受信機で測定し、事前に収集したRSSIデータ（フィンガープリント）を学習した機械学習モデルで、ターゲットがどの区画にあるかを推定します。

BLE信号は人の遮蔽や物品の配置といった環境変化の影響を受けやすく、ターゲット単体のRSSIだけでは「端末が移動した」のか「環境が変化した」のかを区別できません。そこで本研究では、各区画の中心に固定設置した9台のダミービーコン（参照用ビーコン）を環境センサーとして併用するハイブリッド手法を提案しました。ターゲットとダミービーコン全台のRSSIを特徴量として学習させることで、環境変動を含めた電波の振る舞いをモデルに学習させます。

## 手法

比較した測位手法は次の3つです。

| 手法 | 特徴量 | 内容 |
|---|---|---|
| 近接性方式 | ターゲット＋ダミー9台 | ターゲットのRSSIパターン（受信機4台分）と各ダミービーコンのRSSIパターンのユークリッド距離を計算し、最も類似したダミービーコンの区画を推定位置とする |
| 機械学習フィンガープリント法 | 4次元 | ターゲットのRSSI（受信機4台分）のみを特徴量として学習・推定する |
| ハイブリッド手法 | 40次元 | ターゲット＋ダミービーコン9台のRSSI（10台 × 受信機4台）を特徴量として学習・推定する |

機械学習には、決定木、ランダムフォレスト、ガウシアンナイーブベイズ、SVM（RBFカーネル）の4アルゴリズムを用い、同一データセットで精度を比較しました。

## 実験と結果

送信機（ターゲットおよびダミービーコン）と受信機には、事前検証でRSSIが最も安定していた Seeed Studio XIAO ESP32C3 を使用しました。ターゲットを各区画の中心に順番に設置し、1地点あたり200件のRSSIデータを収集して学習・評価に用いました。機器の高さはすべて床上0mです。

平均精度は次のとおりです。

| 手法 | 決定木 | ランダムフォレスト | ナイーブベイズ | SVM |
|---|---|---|---|---|
| 機械学習フィンガープリント法（4次元） | 69.00% | 88.89% | 100% | 99.11% |
| ハイブリッド手法（40次元） | 63.89% | 98.56% | 98.78% | 85.44% |

近接性方式の平均精度は19.33%でした。同一座標に置いたターゲットとダミービーコンのRSSIには平均して約10dBmの定常的な乖離（ビーコンの個体差）があり、距離の類似度に直接依存する近接性方式ではこれが誤判定の原因になりました。

ハイブリッド手法では、ランダムフォレストの精度が88.89%から98.56%へ大きく向上しました。ダミービーコンの変動から環境変化を推測できるようになったためと考えられます。一方、SVMと決定木は40次元化により精度が低下し、高次元ノイズによる過学習の影響が見られました。環境変化の激しい現場では、ハイブリッド手法とランダムフォレストの組み合わせが適していると結論付けました。

## システム構成

```
ターゲット端末1台＋ダミービーコン9台（XIAO ESP32C3）
  │ BLEアドバタイズ（デバイス名: PicoW-Target / Dummy-01〜Dummy-09）
  ▼
受信機4台（XIAO ESP32C3、エリア四隅に配置）
  │ Wi-Fi / HTTP（受信機ID・デバイス名・RSSIを送信）
  ▼
サーバー（PHP / MySQL）
  │ APIで最新RSSIをJSON取得
  ▼
PC（Python / scikit-learn）
  データ収集 → 学習 → 位置推定・結果記録 → 精度解析・グラフ作成
```

ビーコンはデバイス名で識別します。受信機は `PicoW-Target` および `Dummy-` で始まる名前の信号のみをサーバーへ送信します。

## ディレクトリ構成

```
esp32/
├── target_xiao.ino                     # ターゲットビーコン送信機
├── dummy_beacon.ino                    # ダミービーコン送信機（名前を変えて各端末に書き込む）
└── Trilateration_Receiver_esp32.ino    # 受信機（4台）
server/
├── schema.sql              # MySQLテーブル定義
├── receive_rssi.php        # 受信機からのRSSIを受け取りDBへ保存
├── api_get_all_rssi.php    # ターゲット＋ダミー全台の最新RSSIをJSONで返す
└── api_save_pos.php        # 推定位置をDBへ書き戻す
ml/
├── exp2_dummy_name.py                  # 近接性方式による位置推定
├── record_simple.py                    # 4次元データ収集
├── train_compare.py                    # 4次元・4アルゴリズムの学習
├── predict_compare_logging.py          # 4次元の位置推定と結果記録
├── record_advanced.py                  # 40次元データ収集
├── train_advanced_compare.py           # 40次元・4アルゴリズムの学習
├── predict_advanced_compare_logging.py # 40次元の位置推定と結果記録
├── analyze_result.py                   # 実験結果CSVから区画ごとの精度を算出
├── analyze_variance.py                 # ターゲットとダミーのRSSI乖離（個体差）の解析
├── plot_accuracy_map.py                # 区画ごとの精度マップ作成
└── plot_accuracy.py                    # 単体手法とハイブリッド手法の精度比較グラフ
```

## 実行手順

### 1. サーバー

`server/` のPHPファイルをWebサーバーに配置し、MySQLに `server/schema.sql` を適用してRSSI保存用テーブル `rssi_readings` と推定位置保存用テーブル `target_locations` を作成します。各PHPファイル冒頭のDB接続情報（ホスト名、DB名、ユーザー名、パスワード）は環境に合わせて書き換えてください。

### 2. ビーコンと受信機

- ダミービーコン9台に `esp32/dummy_beacon.ino` を書き込み、`BEACON_NAME` を `Dummy-01`〜`Dummy-09` にそれぞれ変更します。ターゲット端末には `esp32/target_xiao.ino` を書き込みます。
- 受信機4台に `esp32/Trilateration_Receiver_esp32.ino` を書き込みます。Wi-FiのSSID・パスワードと受信機番号は、SPIFFS上の `settings.txt`（`SSID:`、`PW:`、`M5NO:` の各行）から読み込む設計です（`settings.txt` の実物は残っていません）。送信先サーバーのホスト名とパスはスケッチ冒頭で設定します。

### 3. データ収集と学習

PCに依存ライブラリをインストールします。

```
pip install -r requirements.txt
```

各スクリプト冒頭の `SERVER_URL` をサーバー環境に合わせて変更してください。

4次元（単体手法）の場合:

```
python ml/record_simple.py 1,1        # 区画ラベルを指定して収集（9区画分繰り返す）
python ml/train_compare.py            # 4アルゴリズムを学習し all_models.pkl に保存
python ml/predict_compare_logging.py  # 位置推定を行い experiment_result.csv に記録
```

40次元（ハイブリッド手法）の場合:

```
python ml/record_advanced.py 1,1                 # 区画ラベルを指定して収集（9区画分繰り返す）
python ml/train_advanced_compare.py              # 4アルゴリズムを学習
python ml/predict_advanced_compare_logging.py    # 位置推定を行い experiment_advanced_result.csv に記録
```

収集スクリプトは1回の実行で30件を記録します。実験では各区画200件になるまで繰り返し実行しました。

近接性方式は、ダミービーコンを各区画に設置した状態で次を実行します。

```
python ml/exp2_dummy_name.py
```

### 4. 解析とグラフ作成

```
python ml/analyze_result.py     # 実験結果CSVと正解ラベルを設定して精度を算出
python ml/analyze_variance.py   # ターゲットとダミーのRSSI乖離を解析
python ml/plot_accuracy_map.py  # 区画ごとの精度を入力してマップを作成
python ml/plot_accuracy.py      # 単体手法とハイブリッド手法の精度比較グラフ
```

## 依存関係

- Python: requests、pandas、numpy、scikit-learn、joblib、matplotlib（`requirements.txt`）
- サーバー: PHP（PDO MySQL）、MySQL
- マイコン: Seeed Studio XIAO ESP32C3（Arduino環境、BLE・Wi-Fi・SPIFFSを使用）

実験データ（CSV）と学習済みモデルは含まれていません。
