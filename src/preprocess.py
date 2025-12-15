import pandas as pd

def get_display_options():
    """
    Returns mappings for the 'Earthquake Magnitude, Damage and Impact' dataset.
    """
    options = {
        'foundation': {
            'Mud Mortar - Stone/Brick': 'r', 
            'Bamboo / Timber': 'w',
            'Cement Mortar - Stone/Brick': 'u',
            'Reinforced Concrete (RC)': 'i',
            'Other': 'h'
        },
        'roof': {
            'Bamboo / Timber - Light Roof': 'n',
            'Bamboo / Timber - Heavy Roof': 'q',
            'Reinforced Concrete (RC)': 'x'
        },
        'ground': {
            'Mud': 'f',
            'Brick / Stone': 'x',
            'Reinforced Concrete (RC)': 'v',
            'Timber': 'z',
            'Other': 'm'
        }
    }
    return options

def format_input_for_model(user_input_dict):
    return pd.DataFrame([user_input_dict])