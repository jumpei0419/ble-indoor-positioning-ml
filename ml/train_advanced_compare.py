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
CSV_FILE = 'advanced_fingerprints.csv'
MODEL_FILE = 'advanced_models_compare.pkl'

def train_all():
    print(f"[{CSV_FILE}] を読み込んでハイブリッドモデルを学習します...")
    
    if not os.path.exists(CSV_FILE):
        print("エラー: CSVファイルがありません。Step 1を実行してください。")
        return

    df = pd.read_csv(CSV_FILE)
    
    # 特徴量 (timestampとlabel以外すべて)
    # これにより Target(4個) + Dummy(36個) = 40個の特徴量が自動選択されます
    feature_cols = [c for c in df.columns if c not in ['timestamp', 'label']]
    
    X = df[feature_cols]
    y = df['label']
    X = X.fillna(-100) # 念のため欠損埋め

    print(f"データ数: {len(df)}行")
    print(f"特徴量の数: {len(feature_cols)}次元 (ターゲット + ダミー)")
    print("学習中...")

    # 4つのモデル定義
    models = {
        'RandomForest': RandomForestClassifier(n_estimators=100, random_state=42),
        'NaïveBayes  ': GaussianNB(),
        'DecisionTree': DecisionTreeClassifier(random_state=42),
        'SVM         ': make_pipeline(StandardScaler(), SVC(kernel='rbf', random_state=42))
    }

    # 学習実行
    trained_models = {}
    for name, model in models.items():
        model.fit(X, y)
        trained_models[name] = model
        print(f" -> {name.strip()} 学習完了")

    # 保存
    # ここで「特徴量の列名」も一緒に保存しておくと、推論時に順番を間違えずに済みます
    save_data = {
        'models': trained_models,
        'feature_names': feature_cols
    }
    
    joblib.dump(save_data, MODEL_FILE)
    print(f"\n全モデルを保存しました: {MODEL_FILE}")

if __name__ == "__main__":
    train_all()