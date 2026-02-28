from pathlib import Path


def load_csv(path: str | Path):
    """Load a CSV file into a DataFrame."""
    import pandas as pd
    print("Loading data from path:", path)
    return pd.read_csv(path, low_memory=False)
