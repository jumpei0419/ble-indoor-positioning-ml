import matplotlib.pyplot as plt
import matplotlib.patches as patches

def create_accuracy_map():
    print("=== 実験結果マップ作成ツール ===")
    
    try:
        rows = int(input("行数 (縦のグリッド数) を入力してください (例: 3): "))
        cols = int(input("列数 (横のグリッド数) を入力してください (例: 3): "))
        grid_size_label = input("グリッドの大きさ表記を入力してください (例: 2m x 2m): ")
    except ValueError:
        print("エラー: 行数と列数は半角数字で入力してください。")
        return

    accuracy_data = []
    
    print("\n--- 各グリッドの精度(%)を入力してください ---")
    print("※ 左上から右へ、順に入力していきます")

    for r in range(rows):
        row_data = []
        for c in range(cols):
            val_str = input(f"グリッド ({r+1}, {c+1}) の精度: ")
            row_data.append(val_str)
        accuracy_data.append(row_data)

    print("\nグラフを作成しています...")
    
    fig, ax = plt.subplots(figsize=(cols * 3, rows * 3))
    
    ax.set_xlim(0, cols)
    ax.set_ylim(0, rows)
    
    ax.set_aspect('equal')
    
    ax.axis('off')

    for r in range(rows):
        for c in range(cols):
            
            x = c
            y = rows - r - 1
            
            rect = patches.Rectangle(
                (x, y), 1, 1, 
                linewidth=2, 
                edgecolor='black', 
                facecolor='white'
            )
            ax.add_patch(rect)
            
            acc_val = accuracy_data[r][c]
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
                color='#333333'
            )
            
            if r == 0 and c == 0:
                ax.text(
                    x + 0.05, y + 0.95, 
                    grid_size_label, 
                    ha='left', va='top', 
                    fontsize=12, 
                    color='blue',
                    style='italic'
                )

    plt.title("Grid Accuracy Map", fontsize=18, pad=20)

    filename = "accuracy_map.png"
    plt.savefig(filename, bbox_inches='tight')
    print(f"完了！ 画像を保存しました: {filename}")
    plt.show()

if __name__ == "__main__":
    create_accuracy_map()
