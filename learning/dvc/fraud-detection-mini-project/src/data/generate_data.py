from pathlib import Path

import numpy as np
import pandas as pd


OUTPUT_PATH = Path("data/raw/transactions.csv")
RANDOM_SEED = 42
ROW_COUNT = 1200


def main() -> None:
    random = np.random.default_rng(RANDOM_SEED)
    categories = np.array(["grocery", "travel", "electronics", "fuel", "utilities"])
    transaction_categories = random.choice(categories, size=ROW_COUNT)
    amounts = random.lognormal(mean=3.5, sigma=0.8, size=ROW_COUNT).round(2)
    merchants = [f"merchant-{number:03d}" for number in random.integers(1, 81, size=ROW_COUNT)]
    fraud_probability = np.where(
        (amounts > 160) | (transaction_categories == "electronics"), 0.18, 0.02
    )

    transactions = pd.DataFrame(
        {
            "transaction_id": [f"txn-{number:05d}" for number in range(ROW_COUNT)],
            "merchant": merchants,
            "category": transaction_categories,
            "amount": amounts,
            "is_fraud": random.binomial(1, fraud_probability),
        }
    )

    transactions.loc[transactions.index[::137], "amount"] = np.nan
    transactions = pd.concat([transactions, transactions.iloc[:8]], ignore_index=True)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    transactions.to_csv(OUTPUT_PATH, index=False)
    print(f"Generated {len(transactions)} synthetic transactions at {OUTPUT_PATH}")


if __name__ == "__main__":
    main()