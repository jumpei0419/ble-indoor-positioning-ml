import requests
import csv
import time
import sys
import os
import datetime

# --- 設定 ---
SERVER_URL = "http://192.168.200.1/factory"
OUTPUT_FILE = 'advanced_fingerprints.csv'
SAMPLES_PER_POINT = 30  # 1カ所あたりのデータ数

TARGET_ID = 'PicoW-Target'
# ★ダミービーコンのIDリスト（順番を変えないでください）
DUMMY_IDS = [
    'Dummy-01', 'Dummy-02', 'Dummy-03', 
    'Dummy-04', 'Dummy-05', 'Dummy-06', 
    'Dummy-07', 'Dummy-08', 'Dummy-09'
]
# ------------

def main():
    if len(sys.argv) < 2:
        print(f"使い方: python record_advanced.py [座標ラベル]")
        print(f"例: python record_advanced.py 1,1")
        return

    label = sys.argv[1]
    
    # ヘッダー作成
    # timestamp, label, Target_Rx1..4, Dummy1_Rx1..4, Dummy2_Rx1..4 ...
    header = ['timestamp', 'label']
    # ターゲット用列
    for i in range(1, 5): header.append(f"{TARGET_ID}_Rx{i}")
    # ダミー用列
    for d_id in DUMMY_IDS:
        for i in range(1, 5): header.append(f"{d_id}_Rx{i}")

    file_exists = os.path.isfile(OUTPUT_FILE)
    
    with open(OUTPUT_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        if not file_exists:
            writer.writerow(header)
            print(f"新規ファイル作成: {OUTPUT_FILE}")

        print(f"--- ハイブリッド手法 データ収集: ラベル '{label}' ---")
        
        count = 0
        while count < SAMPLES_PER_POINT:
            try:
                resp = requests.get(f"{SERVER_URL}/api_get_all_rssi.php", timeout=2)
                if resp.status_code != 200: continue
                data = resp.json()

                # ターゲットがいなければ待機
                if TARGET_ID not in data:
                    print(f"待機中... ({TARGET_ID}が見つかりません)")
                    time.sleep(1)
                    continue

                # 1行分のデータを作成
                row = [datetime.datetime.now(), label]
                
                # ターゲットのRSSI (Rx1~Rx4)
                target_rssi = data.get(TARGET_ID, [-100, -100, -100, -100])
                row.extend(target_rssi)

                # ダミーのRSSI (Rx1~Rx4)
                for d_id in DUMMY_IDS:
                    d_rssi = data.get(d_id, [-100, -100, -100, -100]) # いなければ-100
                    row.extend(d_rssi)

                writer.writerow(row)
                count += 1
                print(f"[{count}/{SAMPLES_PER_POINT}] 保存完了 (Target: {target_rssi})")
                
            except Exception as e:
                print(f"Error: {e}")
            
            time.sleep(1)

    print(f"完了！ '{label}' のハイブリッドデータを保存しました。")

if __name__ == "__main__":
    main()