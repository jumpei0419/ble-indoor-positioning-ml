import matplotlib.pyplot as plt
import numpy as np
import platform

if platform.system() == 'Windows':
    plt.rcParams['font.family'] = 'MS Gothic'  # Windows用フォント
elif platform.system() == 'Darwin':
    plt.rcParams['font.family'] = 'AppleGothic' # Mac用フォント

# --- データの設定 ---
labels = ['Decision Tree\n(決定木)', 'Random Forest\n(ランダムフォレスト)', 'Naïve Bayes\n(ナイーブベイズ)', 'SVM']
single_acc = [69.00, 88.89, 100.00, 99.11]
hybrid_acc = [63.89, 98.56, 98.78, 85.44]

# --- グラフの描画設定 ---
x = np.arange(len(labels))
width = 0.35

fig, ax = plt.subplots(figsize=(10, 6))

rects1 = ax.bar(x - width/2, single_acc, width, label='Single Method (4D)', color='#4c72b0')
rects2 = ax.bar(x + width/2, hybrid_acc, width, label='Hybrid Method (40D)', color='#dd8452')

ax.set_ylabel('Accuracy (%)', fontsize=12)
ax.set_title('Comparison of Positioning Accuracy: Single vs Hybrid Method', fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=11)

ax.set_ylim(0, 125) 

ax.legend(loc='upper right', fontsize=11)
ax.grid(axis='y', linestyle='--', alpha=0.7)

def autolabel(rects):
    for rect in rects:
        height = rect.get_height()
        ax.annotate(f'{height:.2f}%',
                    xy=(rect.get_x() + rect.get_width() / 2, height),
                    xytext=(0, 4),
                    textcoords="offset points",
                    ha='center', va='bottom', fontsize=10, fontweight='bold')

autolabel(rects1)
autolabel(rects2)

plt.tight_layout()
plt.savefig('accuracy_comparison.png', dpi=300)
print("グラフを 'accuracy_comparison.png' として保存しました！")
plt.show()
