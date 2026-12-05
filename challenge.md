# Individualized exercise record

## Exercise

The supplied CSV contained multiple tickers and an extra `Name` field, while the challenge contract requires an NVDA-only six-column dataset.

## Resolution

The ingestion function filters `Name == NVDA`, selects the required six fields, validates dates/OHLCV relationships, sorts chronologically, and creates the next-session label with no future feature values.

## Verification

`tests/test_pipeline.py` checks the row count, required schema, chronological order, and first next-session label. The dataset snapshot is tracked in `data/nvda.csv.dvc`.
