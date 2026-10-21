from pathlib import Path

import pandas as pd


INPUT_PATH = Path("data/raw/transactions.csv")
OUTPUT_PATH = Path("data/processed/clean_transactions.csv")


def main() -> None:
    transactions = pd.read_csv(INPUT_PATH)
    original_rows = len(transactions)
    clean_transactions = transactions.drop_duplicates().dropna()

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    clean_transactions.to_csv(OUTPUT_PATH, index=False)
    print(
        f"Processed {original_rows} rows; "
        f"retained {len(clean_transactions)} clean rows"
    )


if __name__ == "__main__":
    main()