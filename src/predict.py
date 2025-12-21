import os
import pickle
import pandas as pd
import numpy as np
import lightgbm as lgb

# --------------------------------------------------
# PATHS
# --------------------------------------------------
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)

MODEL_PATH = os.path.join(PARENT_DIR, 'models', 'earthquake_model.txt')
FEATURES_PATH = os.path.join(PARENT_DIR, 'models', 'model_features.pkl')


# --------------------------------------------------
# LOAD MODEL & FEATURES
# --------------------------------------------------
def load_model_and_features():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model file missing at {MODEL_PATH}")

    if not os.path.exists(FEATURES_PATH):
        raise FileNotFoundError(f"Feature list missing at {FEATURES_PATH}")

    model = lgb.Booster(model_file=MODEL_PATH)

    with open(FEATURES_PATH, 'rb') as f:
        model_features = pickle.load(f)

    return model, model_features


# --------------------------------------------------
# PREDICTION FUNCTION
# --------------------------------------------------
def make_prediction(user_input_df):
    """
    Takes user input from Streamlit and returns damage grade (1–3).
    """
    try:
        # 1. Load model
        model, model_features = load_model_and_features()

        # 2. Rename columns to match training
        input_data = user_input_df.rename(columns={
            'age': 'age_building'
        }).copy()

        # 3. Default values for missing features
        defaults = {
            'land_surface_condition': 't',
            'foundation_type': 'r',
            'roof_type': 'n',
            'ground_floor_type': 'f',
            'other_floor_type': 'q',
            'position': 's',
            'plan_configuration': 'd',
            'count_floors_pre_eq': 1,
            'height_ft_pre_eq': 10,
            'plinth_area_sq_ft': 500,
        }

        for col, val in defaults.items():
            if col not in input_data.columns:
                input_data[col] = val

        # 4. Add missing model features as 0
        for col in model_features:
            if col not in input_data.columns:
                input_data[col] = 0

        # 5. Ensure correct column order
        input_data = input_data[model_features]

        # 6. Convert categoricals
        cat_cols = input_data.select_dtypes(include='object').columns
        for col in cat_cols:
            input_data[col] = input_data[col].astype('category')

        # 7. Predict
        preds = model.predict(input_data)

        # Multiclass → class index
        pred_class = int(np.argmax(preds, axis=1)[0])

        # Convert 0,1,2 → 1,2,3
        return pred_class + 1

    except Exception as e:
        return f"Prediction failed: {str(e)}"
