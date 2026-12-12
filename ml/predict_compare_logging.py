import time
import requests
import joblib
import pandas as pd
import numpy as np
import datetime
import sys

# --- ★★★ 設定エリア ★★★ ---
SERVER_URL = "http://192.168.200.1/factory"  # 環境に合わせて変更
TARGET_ID = 'PicoW-Target'
MODEL_FILE = 'all_models.pkl'

# 実験設定
MAX_COUNT = 100                # 何回測定したら終了するか (例: 100回)
OUTPUT_FILE = 'experiment_result.csv'  # 保存するファイル名
# ---------------------------

def main_loop():
    print("="*70)
    print(f"     機械学習モデル 比較実験 (自動記録モード: {MAX_COUNT}回)")
    print("="*70)

    # モデル読み込み
    try:
        models = joblib.load(MODEL_FILE)
        print("モデル読み込み完了。")
    except:
        print(f"エラー: {MODEL_FILE} が見つかりません。train_compare.py を実行してください。")
        return

    # データを貯めるリスト
    data_log = []
    
    counter = 0

    print("-" * 70)
    header = f"{'Count':<5} | {'RSSI (Rx1..4)':<18} | {'RF':<8} | {'NB':<8} | {'DT':<8} | {'SVM':<8}"
    print(header)
    print("-" * 70)

    while counter < MAX_COUNT:
        try:
            # 1. APIからデータ取得
            resp = requests.get(f"{SERVER_URL}/api_get_all_rssi.php", timeout=2)
            if resp.status_code != 200: continue
            
            try:
                data = resp.json()
            except:
                continue

            if TARGET_ID not in data:
                time.sleep(1)
                continue

            # ターゲットのデータ取得
            rssi_vals = data[TARGET_ID] # [Rx1, Rx2, Rx3, Rx4]
            
            # DataFrame化
            df_live = pd.DataFrame([rssi_vals], columns=['Rx1', 'Rx2', 'Rx3', 'Rx4'])
            
            # データチェック (欠損値があればスキップ)
            if df_live.isnull().values.any():
                continue

            # --- 2. 全モデルで一斉に予測 ---
            current_preds = {}
            for name, model in models.items():
                pred = model.predict(df_live)[0]
                current_preds[name] = pred

            # --- 3. 画面表示 ---
            counter += 1
            
            rssi_str = f"{int(rssi_vals[0])},{int(rssi_vals[1])},{int(rssi_vals[2])},{int(rssi_vals[3])}"
            
            # モデル名のスペース調整（辞書のキー名に依存）
            rf = current_preds.get('RandomForest', '-')
            nb = current_preds.get('NaïveBayes  ', '-')
            dt = current_preds.get('DecisionTree', '-')
            svm = current_preds.get('SVM         ', '-')

            print(f"{counter}/{MAX_COUNT} | {rssi_str:<18} | {rf:<8} | {nb:<8} | {dt:<8} | {svm:<8}")

            # --- 4. データ記録（辞書形式） ---
            log_entry = {
                'timestamp': datetime.datetime.now(),
                'Rx1': rssi_vals[0],
                'Rx2': rssi_vals[1],
                'Rx3': rssi_vals[2],
                'Rx4': rssi_vals[3],
                'Pred_RandomForest': rf,
                'Pred_NaiveBayes': nb,
                'Pred_DecisionTree': dt,
                'Pred_SVM': svm
            }
            data_log.append(log_entry)

        except KeyboardInterrupt:
            print("\n中断されました。ここまでのデータを保存します。")
            break
        except Exception as e:
            print(f"Error: {e}")
        
        # 測定間隔 (1秒)
        time.sleep(1)

    # --- 終了後の処理 ---
    print("="*70)
    print("測定終了。CSVファイルを作成しています...")
    
    if len(data_log) > 0:
        df_result = pd.DataFrame(data_log)
        df_result.to_csv(OUTPUT_FILE, index=False)
        print(f"保存完了: {OUTPUT_FILE} ({len(df_result)}行)")
        print("Excelなどで開いて解析してください。")
    else:
        print("データが保存されませんでした。")

if __name__ == "__main__":
    main_loop()