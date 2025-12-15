import pickle
import pandas as pd
import numpy as np
import os
import lightgbm as lgb # Required for the model to load

# --- PATHS ---
# We assume you will rename 'earthquake_model.pkl' to 'model.pk1' 
# OR just change the name below to match your actual filename.
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(CURRENT_DIR)
MODEL_PATH = os.path.join(PARENT_DIR, 'models', 'model.pkl') 

def load_system():
    """
    Loads the dictionary containing { 'model': ..., 'risk_mappings': ... }
    """
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Model file missing at {MODEL_PATH}. Did you upload 'earthquake_model.pkl' to the models folder?")
    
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
        model = system['model']
        mappings = system.get('risk_mappings', {})
        
        # 2. Rename App Columns to Match Training Columns
        # App uses: age, count_floors_pre_eq, area_percentage, foundation_type, roof_type, ground_floor_type
        # Training used: age_building, count_floors_pre_eq, ...
        input_data = user_input_df.rename(columns={'age': 'age_building'})
        
        # 3. FILL MISSING FEATURES (The "Bridge")
        # Your model expects many columns the app doesn't ask for. 
        # We must fill them with defaults (medians/modes) to prevent crashes.
        
        # --- Location Risk (Critical) ---
        # Since the app doesn't ask for City/Ward, we use the Global Average Risk
        global_risk = mappings.get('global_mean', 2.0) # Default to 2.0 if missing
        input_data['ward_id_risk'] = global_risk
        input_data['vdcmun_id_risk'] = global_risk
        input_data['district_id_risk'] = global_risk
        
        # --- Structural Counts ---
        # We don't ask for "has_superstructure_timber", so we assume 0 or 1 based on inputs
        # Simple heuristic: If foundation is 'w' (wood), material count is likely 1, else 2
        input_data['material_count'] = input_data.apply(
            lambda x: 1 if x['foundation_type'] in ['w', 'u'] else 2, axis=1
        )
        
        # --- Missing Categoricals ---
        # Fill other required columns with "missing" or most common values
        defaults = {
            'land_surface_condition': 't', # Flat is most common
            'other_floor_type': 'q',       # Timber/Bamboo-Heavy is common
            'position': 's',               # Not attached
            'plan_configuration': 'd',     # Rectangular
            'legal_ownership_status': 'v', # Private
            'count_families': 1,
            'height_percentage': 5,        # Average height
        }
        for col, val in defaults.items():
            input_data[col] = val
            
        # --- Set Data Types ---
        # LightGBM needs 'category' type for text columns
        cat_cols = ['land_surface_condition', 'foundation_type', 'roof_type', 
                   'ground_floor_type', 'other_floor_type', 'position', 
                   'plan_configuration', 'legal_ownership_status']
        
        for col in cat_cols:
            if col in input_data.columns:
                input_data[col] = input_data[col].astype('category')

        # 4. PREDICT
        # The model returns probabilities or classes. 
        # Training script: 0-4. App needs: 1-5.
        
        # Ensure we only pass columns the model actually wants
        # (This prevents "Extra column" errors)
        if hasattr(model, 'feature_name'):
            required_cols = model.feature_name()
            # Add any missing binary flags as 0
            for col in required_cols:
                if col not in input_data.columns:
                    input_data[col] = 0
            # Sort columns to match model order
            input_data = input_data[required_cols]

        prediction_class = model.predict(input_data)
        
        # If model returns an array of probabilities, take argmax
        if len(prediction_class.shape) > 1: 
             prediction_class = np.argmax(prediction_class, axis=1)
             
        # Result is 0,1,2,3,4 -> Convert to 1,2,3,4,5
        final_grade = int(prediction_class[0]) + 1
        return final_grade

    except Exception as e:
        return f"Error: {str(e)}"