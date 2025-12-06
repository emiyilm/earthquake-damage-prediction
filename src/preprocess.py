import pandas as pd

def get_display_options():
    """
    Returns dictionaries to map User-Friendly text to Model Codes.
    Edit these to match your actual dataset documentation!
    """
    options = {
        'foundation': {
            'Mud Mortar - Stone': 'r', 
            'Bamboo / Timber': 'w',
            'Cement - Stone': 'u',
            'Reinforced Concrete': 'i',
            'Other': 'h'
        },
        'roof': {
            'Bamboo / Timber - Heavy': 'n',
            'Bamboo / Timber - Light': 'q',
            'Reinforced Concrete': 'x'
        },
        'ground': {
            'Mud': 'f',
            'Brick / Stone': 'x',
            'Reinforced Concrete': 'v',
            'Timber': 'z',
            'Other': 'm'
        }
    }
    return options

def format_input_for_model(user_input_dict):
    """
    Optional: Add any logic here to scale numbers if your model needs it.
    (e.g., if you used StandardScaler during training, apply it here).
    """
    # For now, just return as a DataFrame
    return pd.DataFrame([user_input_dict])