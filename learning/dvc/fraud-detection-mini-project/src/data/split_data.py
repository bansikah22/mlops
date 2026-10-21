from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split


INPUT_PATH = Path("data/processed/clean_transactions.csv")
OUTPUT_DIRECTORY = Path("data/processed")


def main() -> None:
    transactions = pd.read_csv(INPUT_PATH)
    train, test = train_test_split(
        transactions,
        test_size=0.2,
        random_state=42,
    )

    OUTPUT_DIRECTORY.mkdir(parents=True, exist_ok=True)
    train.to_csv(OUTPUT_DIRECTORY / "train.csv", index=False)
    test.to_csv(OUTPUT_DIRECTORY / "test.csv", index=False)
    print(f"Train: {len(train)} rows, test: {len(test)} rows")


if __name__ == "__main__":
    main()