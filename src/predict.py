import pickle
import pandas as pd
import numpy as np
import os
import lightgbm as lgb 

# --- PATHS ---
# src/predict.py -> (parent) -> models/model_features.pkl
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)

# UPDATED: Now looking for 'model_features.pkl' based on your request
MODEL_PATH = os.path.join(PARENT_DIR, 'models', 'model.pkl') 

def load_system():
    """
    Loads the dictionary containing { 'model': ..., 'risk_mappings': ... }
    """
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"CRITICAL: Could not find file at {MODEL_PATH}. \nMake sure you dragged 'model_features.pkl' into the 'models' folder!")
    
    with open(MODEL_PATH, 'rb') as f:
        data = pickle.load(f)
    return data

def make_prediction(user_input_df):
    """
    Bridges the gap between the App (6 inputs) and the Model (40+ inputs).
    """
    try:
        # 1. Load the System
        system = load_system()
        
        # SAFETY CHECK: Ensure this is the right file type
        if not isinstance(system, dict) or 'model' not in system:
            return f"File Error: 'model.pkl' does not seem to contain the model. Did you upload the right file? (It should contain a dictionary with keys 'model' and 'risk_mappings')"

        model = system['model']
        mappings = system.get('risk_mappings', {})
        
        # 2. Rename App Columns to Match Training Columns
        input_data = user_input_df.rename(columns={'age': 'age_building'})
        
        # 3. FILL MISSING FEATURES (The "Bridge")
        # --- Location Risk ---
        global_risk = mappings.get('global_mean', 2.0)
        input_data['ward_id_risk'] = global_risk
        input_data['vdcmun_id_risk'] = global_risk
        input_data['district_id_risk'] = global_risk
        
        # --- Structural Counts ---
        input_data['material_count'] = input_data.apply(
            lambda x: 1 if x['foundation_type'] in ['w', 'u'] else 2, axis=1
        )
        
        # --- Missing Categoricals ---
        defaults = {
            'land_surface_condition': 't',
            'other_floor_type': 'q',
            'position': 's',
            'plan_configuration': 'd',
            'legal_ownership_status': 'v',
            'count_families': 1,
            'height_percentage': 5,
        }
        for col, val in defaults.items():
            input_data[col] = val
            
        # --- Set Data Types ---
        cat_cols = ['land_surface_condition', 'foundation_type', 'roof_type', 
                   'ground_floor_type', 'other_floor_type', 'position', 
                   'plan_configuration', 'legal_ownership_status']
        
        for col in cat_cols:
            if col in input_data.columns:
                input_data[col] = input_data[col].astype('category')

        # 4. PREDICT
        # Ensure we only pass columns the model actually wants
        if hasattr(model, 'feature_name'):
            required_cols = model.feature_name()
            for col in required_cols:
                if col not in input_data.columns:
                    input_data[col] = 0
            # Sort columns
            input_data = input_data[required_cols]

        prediction_class = model.predict(input_data)
        
        # Handle Array vs Single Value
        if len(prediction_class.shape) > 1: 
             prediction_class = np.argmax(prediction_class, axis=1)
             
        # Result is 0-4 -> Convert to 1-5
        final_grade = int(prediction_class[0]) + 1
        return final_grade

    except Exception as e:
        return f"System Error: {str(e)}"