from src.pipeline import load_nvda, make_training_frame
def test_snapshot():
    df = load_nvda("data/nvda.csv")
    assert len(df) == 1259 and list(df.columns) == ["date","open","high","low","close","volume"]
def test_next_session_label():
    df = load_nvda("data/nvda.csv"); frame = make_training_frame(df)
    assert len(frame) == len(df)-1
    assert frame.iloc[0].target == int(df.iloc[1].close > df.iloc[0].close)
