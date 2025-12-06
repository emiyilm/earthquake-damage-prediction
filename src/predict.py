import pandas as pd
import random
import time

def make_prediction(input_df):
    """
    Simulates a prediction without needing the real model file.
    """
    # 1. Simulate "thinking" time (optional, for UI effect)
    time.sleep(1) 
    
    # 2. Return a random damage grade (1, 2, or 3)
    # 1 = Low Damage, 2 = Medium Damage, 3 = High Damage
    return random.choice([1, 2, 3])

if __name__ == "__main__":
    # This block allows you to run this file by itself to test it
    print("Testing mock prediction...")
    test_result = make_prediction(pd.DataFrame([{}]))
    print(f"Test Result: {test_result}")