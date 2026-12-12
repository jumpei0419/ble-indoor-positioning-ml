import requests
import csv
import time
import sys
import os
import datetime

# --- 設定 ---
SERVER_URL = "http://192.168.200.1/factory"  # ★環境に合わせて変更
OUTPUT_FILE = 'simple_fingerprints.csv'       # 保存ファイル名を変えました
SAMPLES_PER_POINT = 30                        # 1カ所あたりのデータ数
TARGET_ID = 'PicoW-Target'                    # ターゲットの名前
# ----------------

def main():
    if len(sys.argv) < 2:
        print(f"使い方: python record_simple.py [座標ラベル]")
        print(f"例: python record_simple.py 1,1")
        return

    label = sys.argv[1]
    
    # ファイルの準備（ヘッダー作成）
    file_exists = os.path.isfile(OUTPUT_FILE)
    
    with open(OUTPUT_FILE, 'a', newline='') as f:
        writer = csv.writer(f)
        
        # ヘッダー: timestamp, label, Rx1, Rx2, Rx3, Rx4
        if not file_exists:
            header = ['timestamp', 'label', 'Rx1', 'Rx2', 'Rx3', 'Rx4']
            writer.writerow(header)
            print(f"新規ファイル作成: {OUTPUT_FILE}")

        print(f"--- 実験1(単体) データ収集開始: ラベル '{label}' ---")
        
        count = 0
        while count < SAMPLES_PER_POINT:
            try:
                # サーバーからデータ取得（ダミー込みの全データが来るが気にしない）
                resp = requests.get(f"{SERVER_URL}/api_get_all_rssi.php", timeout=2)
                if resp.status_code != 200: continue
                
                data = resp.json()
                
                # ターゲットがいなければ待機
                if TARGET_ID not in data:
                    print(f"待機中... ({TARGET_ID}が見つかりません)")
                    time.sleep(1)
                    continue

                # ターゲットのデータだけを取り出す [Rx1, Rx2, Rx3, Rx4]
                target_rssi = data[TARGET_ID]
                
                # 保存データ作成
                row = [datetime.datetime.now(), label] + target_rssi
                
                writer.writerow(row)
                count += 1
                print(f"[{count}/{SAMPLES_PER_POINT}] 保存: {target_rssi}")
                
            except Exception as e:
                print(f"Error: {e}")
            
            time.sleep(1) # 1秒間隔

    print(f"完了！ '{label}' のデータを保存しました。")

if __name__ == "__main__":
    main()