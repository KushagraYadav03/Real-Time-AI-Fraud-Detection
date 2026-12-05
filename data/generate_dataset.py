import numpy as np
import pandas as pd

from pathlib import Path

np.random.seed(42)

TOTAL_TRANSACTIONS = 10000

amounts = np.random.uniform(10, 50000, TOTAL_TRANSACTIONS).round(2)

transaction_types = np.random.choice(
    ["online", "pos", "transfer"],
    TOTAL_TRANSACTIONS
)

hours = np.random.randint(0, 24, TOTAL_TRANSACTIONS)

fraud_probabilities = np.full(TOTAL_TRANSACTIONS, 0.01)

fraud_probabilities += np.where(amounts > 40000, 0.15, 0)
fraud_probabilities += np.where(transaction_types == "online", 0.04, 0)
fraud_probabilities += np.where(transaction_types == "transfer", 0.06, 0)
fraud_probabilities += np.where(hours <= 5, 0.12, 0)
fraud_probabilities += np.where(
    (amounts > 30000) & (hours <= 5),
    0.20,
    0
)

fraud_probabilities = np.clip(fraud_probabilities, 0, 0.90)

fraud_labels = (
    np.random.random(TOTAL_TRANSACTIONS) < fraud_probabilities
).astype(int)

df = pd.DataFrame({
    "amount": amounts,
    "transaction_type": transaction_types,
    "hour": hours,
    "is_fraud_simulated": fraud_labels
})

output_path = Path("data/transactions.csv")

df.to_csv(output_path, index=False)

print("Dataset generated successfully!")
print(f"Total transactions: {len(df)}")
print(f"Normal transactions: {(df['is_fraud_simulated'] == 0).sum()}")
print(f"Fraud transactions: {(df['is_fraud_simulated'] == 1).sum()}")
print(f"Fraud percentage: {df['is_fraud_simulated'].mean() * 100:.2f}%")
print(f"Saved to: {output_path}")
print("\nDataset preview:")
print(df.head())
