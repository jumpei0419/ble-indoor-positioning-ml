import time
import requests
import joblib
import pandas as pd
import datetime

# --- 設定 ---
SERVER_URL = "http://192.168.200.1/factory"
TARGET_ID = 'PicoW-Target'
# Step 1と同じダミーリスト
DUMMY_IDS = [
    'Dummy-01', 'Dummy-02', 'Dummy-03', 
    'Dummy-04', 'Dummy-05', 'Dummy-06', 
    'Dummy-07', 'Dummy-08', 'Dummy-09'
]

MODEL_FILE = 'advanced_models_compare.pkl'
OUTPUT_FILE = 'experiment_advanced_result.csv'
MAX_COUNT = 100 # 測定回数
# ------------

def main_loop():
    print("="*70)
    print(f"   ハイブリッド手法 (ターゲット+ダミー) 比較実験 : {MAX_COUNT}回")
    print("="*70)

    try:
        loaded_data = joblib.load(MODEL_FILE)
        models = loaded_data['models']
        feature_names = loaded_data['feature_names']
        print("モデル読み込み完了。")
    except:
        print(f"エラー: {MODEL_FILE} がありません。Step 2を実行してください。")
        return

    data_log = []
    counter = 0

    print("-" * 70)
    print(f"{'Count':<5} | {'Target RSSI':<18} | {'RF':<8} | {'NB':<8} | {'DT':<8} | {'SVM':<8}")
    print("-" * 70)

    while counter < MAX_COUNT:
        try:
            resp = requests.get(f"{SERVER_URL}/api_get_all_rssi.php", timeout=2)
            if resp.status_code != 200: continue
            
            try:
                data = resp.json()
            except:
                continue

            if TARGET_ID not in data:
                time.sleep(1)
                continue

            # --- 特徴量ベクトルの作成 (学習時と同じ順番で並べる) ---
            # 1. ターゲット
            current_features = []
            target_rssi = data.get(TARGET_ID, [-100]*4)
            current_features.extend(target_rssi)
            
            # 2. ダミービーコン
            for d_id in DUMMY_IDS:
                d_rssi = data.get(d_id, [-100]*4)
                current_features.extend(d_rssi)

            # DataFrame化
            df_live = pd.DataFrame([current_features], columns=feature_names)

            # --- 全モデルで予測 ---
            preds = {}
            for name, model in models.items():
                preds[name] = model.predict(df_live)[0]

            # --- 表示と記録 ---
            counter += 1
            
            # 画面表示 (ターゲットのRSSIだけ表示して見やすくする)
            rssi_str = f"{int(target_rssi[0])},{int(target_rssi[1])},{int(target_rssi[2])},{int(target_rssi[3])}"
            
            rf = preds.get('RandomForest', '-')
            nb = preds.get('NaïveBayes  ', '-')
            dt = preds.get('DecisionTree', '-')
            svm = preds.get('SVM         ', '-')

            print(f"{counter}/{MAX_COUNT} | {rssi_str:<18} | {rf:<8} | {nb:<8} | {dt:<8} | {svm:<8}")

            # ログ保存用データ
            log_entry = {
                'timestamp': datetime.datetime.now(),
                'Rx1': target_rssi[0], # 解析用にターゲットRSSIだけ残しておく
                'Rx2': target_rssi[1],
                'Rx3': target_rssi[2],
                'Rx4': target_rssi[3],
                'Pred_RandomForest': rf,
                'Pred_NaiveBayes': nb,
                'Pred_DecisionTree': dt,
                'Pred_SVM': svm
            }
            data_log.append(log_entry)

        except Exception as e:
            print(f"Error: {e}")
        
        time.sleep(1)

    # 終了後保存
    if len(data_log) > 0:
        df_result = pd.DataFrame(data_log)
        df_result.to_csv(OUTPUT_FILE, index=False)
        print(f"\n保存完了: {OUTPUT_FILE}")
        print("analyze_advanced_result.py で解析してください。")

if __name__ == "__main__":
    main_loop()