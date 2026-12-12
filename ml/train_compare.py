import pandas as pd
import joblib
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# --- 設定 ---
CSV_FILE = 'simple_fingerprints.csv'
MODEL_FILE = 'all_models.pkl'

def train_all():
    print(f"[{CSV_FILE}] を読み込んで全モデルを学習します...")
    
    if not os.path.exists(CSV_FILE):
        print("エラー: CSVファイルがありません。")
        return

    df = pd.read_csv(CSV_FILE)
    
    # 特徴量 (Rx1~Rx4)
    feature_cols = ['Rx1', 'Rx2', 'Rx3', 'Rx4']
    # もし列名が違う場合の対策
    if not all(c in df.columns for c in feature_cols):
        feature_cols = [c for c in df.columns if c not in ['timestamp', 'label']]

    X = df[feature_cols]
    y = df['label']
    X = X.fillna(-100) # 欠損値埋め

    print(f"データ数: {len(df)}行")
    print("学習中...")

    # --- 4つのモデルを定義 ---
    models = {
        'RandomForest': RandomForestClassifier(n_estimators=100, random_state=42),
        'NaïveBayes  ': GaussianNB(), # 表示を見やすくするためスペース調整
        'DecisionTree': DecisionTreeClassifier(random_state=42),
        'SVM         ': make_pipeline(StandardScaler(), SVC(kernel='rbf', random_state=42))
    }

    # 全て学習させる
    trained_models = {}
    for name, model in models.items():
        model.fit(X, y)
        trained_models[name] = model
        print(f" -> {name.strip()} 学習完了")

    # まとめて保存
    joblib.dump(trained_models, MODEL_FILE)
    print(f"\n全モデルを保存しました: {MODEL_FILE}")

if __name__ == "__main__":
    train_all()