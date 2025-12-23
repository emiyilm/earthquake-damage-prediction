import os
import pickle
import pandas as pd
import numpy as np
import lightgbm as lgb

# ==========================================
# PATHS
# ==========================================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)

MODEL_PATH = os.path.join(PARENT_DIR, "models", "earthquake_model.txt")
FEATURE_PATH = os.path.join(PARENT_DIR, "models", "model_features.pkl")

# ==========================================
# LOAD MODEL SYSTEM
# ==========================================
def load_model():
    model = lgb.Booster(model_file=MODEL_PATH)

    with open(FEATURE_PATH, "rb") as f:
        data = pickle.load(f)

    feature_names = data["features"]
    categorical_features = data["categorical_features"]

    return model, feature_names, categorical_features

# ==========================================
# PREDICTION
# ==========================================
def make_prediction(user_input_df: pd.DataFrame):
    try:
        model, feature_names, cat_features = load_model()

        X = user_input_df.copy()

        # --------------------------------------------------
        # Add missing columns
        # --------------------------------------------------
        for col in feature_names:
            if col not in X.columns:
                X[col] = np.nan if col in cat_features else 0

        # --------------------------------------------------
        # Enforce categorical dtypes (CRITICAL)
        # --------------------------------------------------
        for col in cat_features:
            X[col] = X[col].astype("category")

        # --------------------------------------------------
        # Correct column order
        # --------------------------------------------------
        X = X[feature_names]

        # --------------------------------------------------
        # Predict
        # --------------------------------------------------
        preds = model.predict(X)
        damage_class = int(np.argmax(preds, axis=1)[0])

        return damage_class

    except Exception as e:
        return f"Error: {str(e)}"
