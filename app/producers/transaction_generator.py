
import json
import time
import random
from datetime import datetime, timezone
from uuid import uuid4

from faker import Faker
from kafka import KafkaProducer

fake = Faker()

KAFKA_TOPIC = "transactions"
KAFKA_SERVER = "localhost:9092"


def create_transaction():
    return {
        "transaction_id": str(uuid4()),
        "user_id": random.randint(1000, 9999),
        "amount": round(random.uniform(10, 50000), 2),
        "merchant": fake.company(),
        "location": fake.city(),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "transaction_type": random.choice(["online", "pos", "transfer"]),
        "is_fraud_simulated": random.random() < 0.05
    }


def main():
    producer = KafkaProducer(
        bootstrap_servers=KAFKA_SERVER,
        value_serializer=lambda value: json.dumps(value).encode("utf-8")
    )

    print("Transaction producer started...")

    try:
        while True:
            transaction = create_transaction()

            producer.send(KAFKA_TOPIC, value=transaction)
            producer.flush()

            print("Sent:", transaction)

            time.sleep(1)

    except KeyboardInterrupt:
        print("Producer stopped.")

    finally:
        producer.close()


if __name__ == "__main__":
    main()
