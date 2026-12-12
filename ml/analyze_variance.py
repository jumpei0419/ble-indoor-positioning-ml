import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

# --- 設定 ---
CSV_FILE = 'advanced_fingerprints.csv'
TARGET_ID = 'PicoW-Target'

# ★ どのラベル（座標）に、どのダミービーコンが置かれているかの対応表
# 例: '1,1' の場所には 'Dummy-01' が置かれている
LOCATION_MAPPING = {
    '1,1': 'Dummy-01',
    '1,2': 'Dummy-02',
    '1,3': 'Dummy-03',
    '2,1': 'Dummy-04',
    '2,2': 'Dummy-05',
    '2,3': 'Dummy-06',
    '3,1': 'Dummy-07',
    '3,2': 'Dummy-08',
    '3,3': 'Dummy-09'
}
# ------------

def analyze_variance():
    print(f"[{CSV_FILE}] を読み込んでビーコンの個体差を解析します...\n")
    
    if not os.path.exists(CSV_FILE):
        print("エラー: CSVファイルが見つかりません。")
        return

    df = pd.read_csv(CSV_FILE)
    
    # 欠損値（-100）は解析に悪影響を与えるため、計算から除外するか補完する
    # 今回は純粋な電波の比較のため、-100のデータは一旦除外して比較します
    df = df.replace(-100, np.nan)

    all_diffs = [] # 全体の乖離の平均を出すためのリスト

    print("=== 同じ場所における ターゲット vs ダミー の平均RSSI乖離 ===")
    print(f"{'Label':<6} | {'Dummy ID':<10} | {'Rx1差':<6} | {'Rx2差':<6} | {'Rx3差':<6} | {'Rx4差':<6} | {'平均乖離'}")
    print("-" * 65)

    # グラフ描画用のデータ保存リスト
    plot_data = []
    labels_list = []

    # 各座標ごとにデータを抽出して比較
    for label, dummy_id in LOCATION_MAPPING.items():
        # その座標で測定したデータのみを抽出
        df_loc = df[df['label'].astype(str) == label]
        
        if df_loc.empty:
            continue

        diffs = []
        rx_diff_strs = []

        # Rx1 から Rx4 までの比較
        for i in range(1, 5):
            target_col = f"{TARGET_ID}_Rx{i}"
            dummy_col = f"{dummy_id}_Rx{i}"

            if target_col in df_loc.columns and dummy_col in df_loc.columns:
                # それぞれの平均RSSIを計算（NaNは無視）
                target_mean = df_loc[target_col].mean()
                dummy_mean = df_loc[dummy_col].mean()
                
                if pd.notna(target_mean) and pd.notna(dummy_mean):
                    # 絶対値で「どれくらいズレているか」を計算
                    diff = abs(target_mean - dummy_mean)
                    diffs.append(diff)
                    rx_diff_strs.append(f"{diff:.1f}")
                else:
                    rx_diff_strs.append("N/A")
            else:
                rx_diff_strs.append("N/A")

        # その場所での平均乖離
        if diffs:
            avg_diff = np.mean(diffs)
            all_diffs.append(avg_diff)
            plot_data.append(diffs)
            labels_list.append(label)
            
            print(f"{label:<6} | {dummy_id:<10} | {rx_diff_strs[0]:<6} | {rx_diff_strs[1]:<6} | {rx_diff_strs[2]:<6} | {rx_diff_strs[3]:<6} | {avg_diff:.1f} dBm")

    print("-" * 65)
    if all_diffs:
        overall_diff = np.mean(all_diffs)
        print(f"★ 全体の平均乖離 (個体差の平均): 約 {overall_diff:.1f} dBm")
        print("-> 近接性方式では、この差が『位置のズレ』として直接影響します。")

    # --- グラフ描画（箱ひげ図） ---
    if plot_data:
        try:
            plt.figure(figsize=(10, 6))
            
            # 箱ひげ図でばらつきを表示
            plt.boxplot(plot_data, labels=labels_list)
            
            plt.title('RSSI Deviation between Target and Dummy Beacon at Same Location', fontsize=14)
            plt.xlabel('Grid Location', fontsize=12)
            plt.ylabel('RSSI Absolute Difference (dBm)', fontsize=12)
            plt.axhline(y=overall_diff, color='r', linestyle='--', label=f'Overall Average: {overall_diff:.1f} dBm')
            
            plt.grid(True, axis='y', linestyle='--', alpha=0.7)
            plt.legend()
            
            out_png = 'beacon_variance_plot.png'
            plt.savefig(out_png)
            print(f"\nグラフを保存しました: {out_png}")
            plt.show()
            
        except Exception as e:
            print(f"グラフ描画エラー: {e}")

if __name__ == "__main__":
    analyze_variance()