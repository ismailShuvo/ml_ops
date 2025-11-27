#!/bin/bash

set -e

echo "=== STEP 1: Build Docker Images ==="
docker compose build --no-cache

echo "=== STEP 2: Start MLflow, API, Prometheus, Grafana ==="
docker compose up -d mlflow iris-api prometheus grafana

echo "=== STEP 3: Wait for MLflow to be healthy ==="
ELAPSED=0
while [ $ELAPSED -lt 120 ]; do
    STATUS=$(docker inspect --format='{{json .State.Health.Status}}' mlflow_server | tr -d '"')
    if [ "$STATUS" == "healthy" ]; then
        echo "MLflow is READY!"
        break
    fi

    echo "Waiting... ($ELAPSED sec) MLflow status: $STATUS"
    sleep 2
    ELAPSED=$((ELAPSED+2))
done

if [ "$STATUS" != "healthy" ]; then
    echo "MLflow did not become healthy in time."
    exit 1
fi

echo "=== STEP 4: Run Trainer Container ==="
docker compose run --rm trainer

echo "=== STEP 5: Collect MLflow Artifacts ==="
mkdir -p artifacts
cp -r mlruns artifacts/ || echo "No artifacts found"

echo "=== STEP 6: Check Container Status ==="
docker ps --format "table {{.Names}}\t{{.Status}}"

echo "=== STEP 7: Test API health ==="
ELAPSED=0
while [ $ELAPSED -lt 60 ]; do
    STATUS=$(docker exec iris_api_container curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/health || echo 000)
    if [ "$STATUS" == "200" ]; then
        echo "API is healthy!"
        break
    fi

    echo "API not ready yet... ($ELAPSED sec) STATUS: $STATUS"
    sleep 2
    ELAPSED=$((ELAPSED+2))
done

if [ "$STATUS" != "200" ]; then
    echo "API did not become healthy."
    exit 1
fi

echo "=== PIPELINE SUCCESS ==="

