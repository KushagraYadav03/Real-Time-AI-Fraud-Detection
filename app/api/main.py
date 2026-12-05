
import json

import redis

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware


redis_client = redis.Redis(
    host="localhost",
    port=6379,
    db=0,
    decode_responses=True
)

app = FastAPI(
    title="Real-Time AI Fraud Detection API",
    description="API for real-time transaction monitoring and fraud detection",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:8501",
        "http://127.0.0.1:8501"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


def get_all_transactions():
    try:
        transactions = []

        for key in redis_client.scan_iter(match="transaction:*"):
            value = redis_client.get(key)

            if value:
                transactions.append(json.loads(value))

        return transactions

    except redis.RedisError as error:
        raise HTTPException(
            status_code=503,
            detail=f"Redis unavailable: {str(error)}"
        )


@app.get("/")
def root():
    return {
        "message": "Real-Time AI Fraud Detection API",
        "status": "running"
    }


@app.get("/health")
def health():
    try:
        redis_client.ping()

        return {
            "api_status": "healthy",
            "redis_status": "connected"
        }

    except redis.RedisError:
        raise HTTPException(
            status_code=503,
            detail="Redis connection failed"
        )


@app.get("/transactions")
def get_transactions(
    limit: int = Query(default=50, ge=1, le=500)
):
    transactions = get_all_transactions()

    transactions.sort(
        key=lambda item: item.get("timestamp", ""),
        reverse=True
    )

    return {
        "total": len(transactions),
        "returned": min(limit, len(transactions)),
        "transactions": transactions[:limit]
    }


@app.get("/fraud/summary")
def fraud_summary():
    transactions = get_all_transactions()

    total = len(transactions)

    fraud_count = sum(
        item.get("predicted_fraud") == 1
        for item in transactions
    )

    normal_count = total - fraud_count

    return {
        "total_transactions": total,
        "fraud_transactions": fraud_count,
        "normal_transactions": normal_count,
        "fraud_percentage": round(
            fraud_count / total * 100, 2
        ) if total else 0
    }


@app.get("/fraud/alerts")
def fraud_alerts(
    limit: int = Query(default=50, ge=1, le=500)
):
    transactions = get_all_transactions()

    alerts = [
        item for item in transactions
        if item.get("predicted_fraud") == 1
    ]

    alerts.sort(
        key=lambda item: item.get("timestamp", ""),
        reverse=True
    )

    return {
        "total_alerts": len(alerts),
        "alerts": alerts[:limit]
    }
