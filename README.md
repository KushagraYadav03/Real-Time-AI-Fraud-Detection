# Real-Time AI Fraud Detection

A demo pipeline that generates synthetic transactions, streams them through
Kafka, predicts possible fraud with a scikit-learn model, stores the results in
Redis, and displays live monitoring data in a Streamlit dashboard.

> **Note:** This project uses simulated data and a model trained on synthetic
> labels. It is for learning and demonstration only, not for real financial
> decisions.

## Architecture

1. `data/generate_dataset.py` creates the CSV dataset used to train the model.
2. `app/services/train_model.py` trains a Random Forest classifier and saves
   it to `models/fraud_detection_model.joblib`.
3. `app/producers/transaction_generator.py` generates synthetic transactions
   and publishes them to the Kafka `transactions` topic.
4. `app/consumers/transaction_consumer.py` reads transactions, predicts fraud,
   and stores the enriched records in Redis.
5. `app/api/main.py` exposes transaction data and fraud summaries from Redis.
6. `frontend/dashboard.py` displays live transactions, summaries, and alerts.

Kafka and Redis are configured in `docker-compose.yml`. Redis is the runtime
store; this project does not currently use a SQL database.

## Requirements

- Python 3.10 or later
- Docker Desktop with Docker Compose

Install the Python dependencies from the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install fastapi "uvicorn[standard]" kafka-python redis joblib pandas scikit-learn numpy Faker requests streamlit
```

## Run locally

Run each command from the project root. Keep the API, consumer, producer, and
dashboard running in separate terminals.

### 1. Start Kafka and Redis

```powershell
docker compose up -d
```

### 2. Generate training data (optional)

The repository includes `data/transactions.csv`. Regenerate it with:

```powershell
python data/generate_dataset.py
```

### 3. Train the model

The repository includes a trained model file. To train it again:

```powershell
python -m app.services.train_model
```

The script reads `data/transactions.csv` and writes
`models/fraud_detection_model.joblib`.

### 4. Start the API

```powershell
python -m uvicorn app.api.main:app --host 127.0.0.1 --port 8001
```

The API documentation is available at <http://127.0.0.1:8001/docs>.

### 5. Start the transaction consumer

```powershell
python -m app.consumers.transaction_consumer
```

### 6. Start the transaction producer

```powershell
python -m app.producers.transaction_generator
```

### 7. Start the dashboard

```powershell
streamlit run frontend/dashboard.py
```

Open the URL printed by Streamlit (usually <http://localhost:8501>). The
dashboard refreshes automatically and reads data from the API on port `8001`.

## API endpoints

| Endpoint | Description |
| --- | --- |
| `GET /health` | API and Redis health |
| `GET /transactions?limit=50` | Recent transactions (limit: 1–500) |
| `GET /fraud/summary` | Transaction and predicted-fraud counts |
| `GET /fraud/alerts?limit=50` | Recent transactions predicted as fraud |

Stop the Kafka and Redis containers when finished:

```powershell
docker compose down
```
