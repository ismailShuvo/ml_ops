MLOps Project – Iris API with MLflow Tracking
Project Overview

This project demonstrates an end-to-end MLOps workflow for training, deploying, and monitoring a machine learning model using Docker, FastAPI, MLflow, and Jenkins.

The main components include:

ML model training using a dedicated trainer container.

Experiment tracking using MLflow server.

REST API deployment for model inference.

CI/CD pipeline using Jenkins.

Containerization with Docker for reproducibility.

Project Structure
ml_ops/
├── app.py                  # FastAPI app for serving predictions
├── main.py                 # Main script for API or testing
├── train.py                # Training script
├── Dockerfile.api          # Dockerfile for API container
├── Dockerfile.mlflow       # Dockerfile for MLflow server
├── Dockerfile.trainer      # Dockerfile for trainer container
├── docker-compose.yml      # Docker Compose file for orchestrating containers
├── Jenkinsfile             # Jenkins pipeline configuration
├── mlruns/                 # MLflow experiment runs and artifacts
├── mlflow.db/              # MLflow SQLite database for tracking experiments
├── requirements.txt        # Python dependencies
├── db/                     # Database files if any
├── README.md               # Project documentation
└── __pycache__/            # Python compiled cache files

Docker Setup

1. Dockerfiles

API (Dockerfile.api)

Based on python:3.11-slim

Installs Python dependencies from requirements.txt

Copies API source code

Exposes port 8000

Runs uvicorn app:app for serving FastAPI

MLflow (Dockerfile.mlflow)

Based on python:3.11-slim

Creates /mlflow/mlruns and /mlflow/db directories

Exposes port 5000

Runs MLflow server with SQLite backend

Trainer (Dockerfile.trainer)

Based on python:3.11-slim

Installs Python dependencies

Runs train.py for model training

2. Docker Compose (docker-compose.yml)

Orchestrates iris-api, mlflow, and trainer containers.

Maps ports:

API → 8000

MLflow → 5000

Enables network communication between containers.

Jenkins CI/CD Pipeline

The Jenkinsfile automates the following stages:

Build Docker Images

Builds API, trainer, and MLflow images.

Start MLflow Server

Starts MLflow container.

Waits until the server is reachable using curl.

Train Model

Runs the training script inside the trainer container.

Saves model artifacts to mlruns/.

Collect Artifacts

Copies MLflow artifacts for tracking and archival.

Deploy API

Launches the API container.

Verify Deployment

Checks that the API container is running.

Test API

Executes a health check inside the container with retries.

Ensures API responds with {"status":"ok"} before proceeding.

Post Actions

Archives MLflow artifacts on success.

Logs pipeline failure if any stage fails.

Health Check

From Jenkins or host machine:

curl -s http://127.0.0.1:8000/health
# Expected output: {"status":"ok"}

Requirements
fastapi
uvicorn[standard]
pandas
numpy
scikit-learn
mlflow

How to Run Locally

Clone the repository:

git clone https://github.com/<your-username>/ml_ops.git
cd ml_ops


Build Docker images:

docker compose build --no-cache


Start MLflow server:

docker compose up -d mlflow


Train model:

docker compose run --rm trainer


Start API:

docker compose up -d iris-api


Test API:

curl http://127.0.0.1:8000/health

CI/CD Pipeline with Jenkins

Install Jenkins on the host.

Copy Jenkinsfile into your project.

Configure a Jenkins job pointing to your Git repository.

Pipeline stages will automatically:

Build images

Start MLflow

Train model

Deploy API

Run health checks

Archive artifacts

Author

MD. Ismail Bhuiyan
📧 ismailshuvo13@gmail.com

📱 01839376607
