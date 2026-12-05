import json
from pathlib import Path

import joblib
import pandas as pd
import redis

from kafka import KafkaConsumer

KAFKA_TOPIC = "transactions"
KAFKA_SERVER = "localhost:9092"
MODEL_PATH = Path("models/fraud_detection_model.joblib")

redis_client = redis.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True
)


def main():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

    model = joblib.load(MODEL_PATH)
    print("ML model loaded successfully!")

    redis_client.ping()
    print("Redis connected successfully!")

    consumer = KafkaConsumer(
        KAFKA_TOPIC,
        bootstrap_servers=KAFKA_SERVER,
        auto_offset_reset="latest",
        enable_auto_commit=True,
        value_deserializer=lambda message: json.loads(message.decode("utf-8"))
    )

    print("Real-time fraud detection consumer started...")
    print("Waiting for transactions...\n")

    try:
        for message in consumer:
            transaction = message.value

            hour = pd.to_datetime(
                transaction["timestamp"],
                utc=True
            ).hour

            features = pd.DataFrame([{
                "amount": transaction["amount"],
                "transaction_type": transaction["transaction_type"],
                "hour": hour
            }])

            prediction = int(model.predict(features)[0])
            probability = float(model.predict_proba(features)[0][1])

            transaction["predicted_fraud"] = prediction
            transaction["fraud_probability"] = round(probability, 4)

            transaction_id = transaction["transaction_id"]

            saved = redis_client.set(
                f"transaction:{transaction_id}",
                json.dumps(transaction)
            )

            print(f"Transaction ID: {transaction_id}")
            print(f"Amount: ₹{transaction['amount']}")
            print(f"Type: {transaction['transaction_type']}")
            print(f"Predicted Fraud: {'YES' if prediction == 1 else 'NO'}")
            print(f"Fraud Probability: {probability:.2%}")
            print(f"Redis Status: {'Saved' if saved else 'Failed'}")
            print("-" * 50)

    except KeyboardInterrupt:
        print("\nConsumer stopped.")

    finally:
        consumer.close()


if __name__ == "__main__":
    main()
