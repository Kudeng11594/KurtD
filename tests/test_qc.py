from src import qc
import pandas as pd

def test_load_and_summarize():
    df = pd.DataFrame({'a':[1,2,3]})
    summary = qc.summarize(df)
    assert summary['count'] == 3
    assert isinstance(summary['defects'], dict)
