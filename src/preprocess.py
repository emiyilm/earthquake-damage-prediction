import pandas as pd

def get_display_options():
    options = {
        'foundation': {
            'Çamur Harcı - Taş/Tuğla': 'r', 
            'Bambu / Kereste': 'w',
            'Çimento Harcı - Taş/Tuğla': 'u',
            'Betonarme (RC)': 'i',
            'Diğer': 'h'
        },
        'roof': {
            'Bambu / Kereste - Hafif Çatı': 'n',
            'Bambu / Kereste - Ağır Çatı': 'q',
            'Betonarme (RC)': 'x'
        },
        'ground': {
            'Çamur': 'f',
            'Tuğla / Taş': 'x',
            'Betonarme (RC)': 'v',
            'Kereste': 'z',
            'Diğer': 'm'
        }
    }
    return options

def format_input_for_model(user_input_dict):
    return pd.DataFrame([user_input_dict])