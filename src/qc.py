import pandas as pd


def load_data(path):
    """Load dataset from CSV path."""
    return pd.read_csv(path)


def detect_defects(df):
    """Placeholder: analyze and return defects summary."""
    # TODO: implement image-based or sensor-based QC logic
    return {'rows': len(df)}


def summarize(df):
    return {
        'count': len(df),
        'defects': detect_defects(df)
    }
