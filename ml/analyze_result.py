import pandas as pd
import matplotlib.pyplot as plt
import os

# --- ★★★ 設定エリア ★★★ ---
# 解析したいCSVファイル名
CSV_FILE = 'experiment_result.csv'

# 【重要】この実験を行った場所（正解のラベル）をここに書いてください
# 例: (1,1)のマスで実験したなら '1,1'
TRUE_LABEL = '1,1' 
# ---------------------------

def analyze():
    print(f"[{CSV_FILE}] の解析を開始します...")
    print(f"設定された正解ラベル: {TRUE_LABEL}")
    
    if not os.path.exists(CSV_FILE):
        print("エラー: CSVファイルが見つかりません。")
        return

    try:
        df = pd.read_csv(CSV_FILE)
    except Exception as e:
        print(f"読み込みエラー: {e}")
        return

    # データ数
    total_samples = len(df)
    print(f"データ総数: {total_samples}件")

    if total_samples == 0:
        print("データが空です。")
        return

    # 評価するモデルの列名（predict_compare_logging.pyの出力に合わせる）
    model_cols = {
        'RandomForest': 'Pred_RandomForest',
        'NaiveBayes':   'Pred_NaiveBayes',
        'DecisionTree': 'Pred_DecisionTree',
        'SVM':          'Pred_SVM'
    }

    results = {}
    
    print("-" * 50)
    print(f"{'Model':<15} | {'Accuracy':<10} | {'Correct/Total'}")
    print("-" * 50)

    # 各モデルの精度を計算
    for name, col_name in model_cols.items():
        if col_name not in df.columns:
            print(f"警告: {col_name} 列が見つかりません。")
            continue

        # 正解と一致した行をカウント
        # 文字列として比較するために .astype(str) を使用
        correct_count = df[df[col_name].astype(str) == str(TRUE_LABEL)].shape[0]
        accuracy = (correct_count / total_samples) * 100
        
        results[name] = accuracy
        
        print(f"{name:<15} | {accuracy:.1f}%      | {correct_count}/{total_samples}")

    print("-" * 50)

    # --- グラフ描画 ---
    try:
        # 棒グラフを作成
        names = list(results.keys())
        values = list(results.values())
        
        plt.figure(figsize=(10, 6))
        bars = plt.bar(names, values, color=['#4285F4', '#EA4335', '#FBBC05', '#34A853'])
        
        plt.title(f'Accuracy Comparison (True Label: {TRUE_LABEL})')
        plt.ylabel('Accuracy (%)')
        plt.ylim(0, 100) # 0%〜100%の範囲に固定
        plt.grid(True, axis='y', linestyle='--', alpha=0.7)

        # 棒の上に数値を表示
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height + 1,
                     f'{height:.1f}%',
                     ha='center', va='bottom', fontsize=12, fontweight='bold')

        # 保存
        out_png = 'analysis_result.png'
        plt.savefig(out_png)
        print(f"\nグラフを保存しました: {out_png}")
        plt.show() # 画面に表示

    except Exception as e:
        print(f"グラフ描画エラー: {e}")

if __name__ == "__main__":
    analyze()