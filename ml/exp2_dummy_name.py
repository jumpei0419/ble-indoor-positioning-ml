import time
import requests
import numpy as np

# --- 設定 ---
# サーバーURL
SERVER_URL = "http://192.168.200.1/factory"  # ★あなたの環境に合わせて変更

# ターゲットの名前
TARGET_NAME = 'PicoW-Target'

# ダミービーコンの名前と設置場所の定義
# { '名前': '座標(x,y)' }
DUMMY_LOCATIONS = {
    'Dummy-01': '1,1',
    'Dummy-02': '1,2',
    'Dummy-03': '2,1',
    'Dummy-04': '2,2',
    # 9グリッドの場合はここに追加してください
    # 'Dummy-05': '2,2', ...
}
# --- 設定ここまで ---

def calculate_distance(vec1, vec2):
    """ユークリッド距離（似てなさ）を計算"""
    # 圏外(-100)同士の比較で誤差が出ないよう、少し重み付けしても良いですが
    # ここではシンプルにそのまま計算します
    return np.linalg.norm(np.array(vec1) - np.array(vec2))

def main_loop():
    print(f"実験2: ダミービーコンのみ (名前識別版) 開始...")
    print(f"API接続先: {SERVER_URL}/api_get_all_rssi.php")

    while True:
        try:
            # 1. サーバーから全員のデータを取得
            resp = requests.get(f"{SERVER_URL}/api_get_all_rssi.php", timeout=3)
            
            if resp.status_code != 200:
                print(f"Server Error: {resp.status_code}")
                time.sleep(1)
                continue

            data = resp.json() # {"PicoW-Target": [-80...], "Dummy-01": [-70...]}

            # ターゲットが見つからない場合
            if TARGET_NAME not in data:
                print("ターゲットのデータがありません (Wait...)")
                time.sleep(1)
                continue

            target_rssi = data[TARGET_NAME]
            
            # 全員圏外(-100の配列)ならスキップ
            if all(x == -100.0 for x in target_rssi):
                print("ターゲットは圏外です")
                time.sleep(1)
                continue

            # 2. 全ダミーとの距離を比較
            min_dist = float('inf')
            best_location = "Unknown"
            best_dummy_name = ""

            print("-" * 30)
            print(f"Target RSSI: {target_rssi}")

            for dummy_name, location in DUMMY_LOCATIONS.items():
                if dummy_name in data:
                    dummy_rssi = data[dummy_name]
                    
                    # ダミー側もデータが生きているか確認（全員-100なら無視）
                    if all(x == -100.0 for x in dummy_rssi):
                        continue

                    # 距離計算
                    dist = calculate_distance(target_rssi, dummy_rssi)
                    
                    # ログ表示（デバッグ用）
                    # print(f" vs {dummy_name} ({location}): 距離 {dist:.2f}")

                    if dist < min_dist:
                        min_dist = dist
                        best_location = location
                        best_dummy_name = dummy_name

            if best_dummy_name != "":
                print(f"★ 判定: {best_dummy_name} の近く (座標: {best_location}) / 距離: {min_dist:.2f}")

                # 3. 結果をサーバーに保存
                if "," in best_location:
                    parts = best_location.split(',')
                    x, y = parts[0], parts[1]
                    requests.get(f"{SERVER_URL}/api_save_pos.php?x={x}&y={y}", timeout=1)
            else:
                print("有効なダミービーコンが見つかりませんでした")

        except Exception as e:
            print(f"エラー: {e}")

        time.sleep(2)

if __name__ == "__main__":
    main_loop()