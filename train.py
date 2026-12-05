import json
from src.pipeline import train
if __name__ == "__main__": print(json.dumps(train("data/nvda.csv", "models/nvda.joblib"), indent=2))
