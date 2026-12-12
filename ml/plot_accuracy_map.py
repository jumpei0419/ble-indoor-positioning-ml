import matplotlib.pyplot as plt
import matplotlib.patches as patches

def create_accuracy_map():
    print("=== 実験結果マップ作成ツール ===")
    
    # 1. 基本設定の入力
    try:
        rows = int(input("行数 (縦のグリッド数) を入力してください (例: 3): "))
        cols = int(input("列数 (横のグリッド数) を入力してください (例: 3): "))
        grid_size_label = input("グリッドの大きさ表記を入力してください (例: 2m x 2m): ")
    except ValueError:
        print("エラー: 行数と列数は半角数字で入力してください。")
        return

    # 2. 各グリッドの精度データの入力
    # データは2次元リストとして保持します
    accuracy_data = []
    
    print("\n--- 各グリッドの精度(%)を入力してください ---")
    print("※ 左上から右へ、順に入力していきます")

    for r in range(rows):
        row_data = []
        for c in range(cols):
            # わかりやすく (1,1) (1,2) ... のように表示して入力を促す
            val_str = input(f"グリッド ({r+1}, {c+1}) の精度: ")
            row_data.append(val_str)
        accuracy_data.append(row_data)

    # 3. マップの描画
    print("\nグラフを作成しています...")
    
    # 図のサイズをグリッド数に合わせて自動調整
    fig, ax = plt.subplots(figsize=(cols * 3, rows * 3))
    
    # 軸の範囲設定
    ax.set_xlim(0, cols)
    ax.set_ylim(0, rows)
    
    # アスペクト比を1:1（正方形）に固定
    ax.set_aspect('equal')
    
    # 余計な軸目盛りを消す
    ax.axis('off')

    # グリッドを描画していくループ
    for r in range(rows):
        for c in range(cols):
            # 座標計算
            # matplotlibは左下が(0,0)ですが、行列は左上が(0,0)なのでY軸を反転させる計算をします
            x = c
            y = rows - r - 1
            
            # --- 四角形（グリッド）を描画 ---
            # facecolorを変えると色分けも可能です（今回は白で統一）
            rect = patches.Rectangle(
                (x, y), 1, 1, 
                linewidth=2, 
                edgecolor='black', 
                facecolor='white'
            )
            ax.add_patch(rect)
            
            # --- 精度の数値を表示（中央） ---
            acc_val = accuracy_data[r][c]
            # 数値に%がついていなければつける処理（入力の手間を省くため）
            if "%" not in acc_val:
                display_text = f"{acc_val}%"
            else:
                display_text = acc_val
            
            ax.text(
                x + 0.5, y + 0.5, 
                display_text, 
                ha='center', va='center', 
                fontsize=20, 
                fontweight='bold',
                color='#333333' # 濃いグレー
            )
            
            # --- グリッドサイズの表記（左上のマス: r=0, c=0 だけに表示） ---
            if r == 0 and c == 0:
                ax.text(
                    x + 0.05, y + 0.95, 
                    grid_size_label, 
                    ha='left', va='top', 
                    fontsize=12, 
                    color='blue',
                    style='italic'
                )

    # タイトル
    plt.title("Grid Accuracy Map", fontsize=18, pad=20)
    
    # 保存と表示
    filename = "accuracy_map.png"
    plt.savefig(filename, bbox_inches='tight')
    print(f"完了！ 画像を保存しました: {filename}")
    plt.show()

if __name__ == "__main__":
    create_accuracy_map()