pipeline {
    agent any

    environment {
        COMPOSE_PROJECT_NAME = "iris_project"
    }

    stages {
        stage('Build Docker Images') {
            steps {
                echo "Building Docker images..."
                sh 'docker compose build --no-cache'
            }
        }

        stage('Start MLflow & Exporter & API Stack') {
            steps {
                echo "Starting MLflow, exporter, API, trainer, Prometheus, Grafana..."
                sh 'docker compose up -d mlflow mlflow_exporter iris-api trainer prometheus grafana'

                echo "Waiting for MLflow to be healthy..."
                sh '''
                ELAPSED=0
                while [ $ELAPSED -lt 120 ]; do
                    STATUS=$(docker inspect --format='{{json .State.Health.Status}}' mlflow_server | tr -d '"')
                    if [ "$STATUS" = "healthy" ]; then
                        echo "MLflow is ready!"
                        break
                    else
                        echo "Waiting for MLflow... ($ELAPSED sec)"
                        sleep 2
                        ELAPSED=$((ELAPSED+2))
                    fi
                done
                if [ "$STATUS" != "healthy" ]; then
                    echo "MLflow did not become healthy in time."
                    exit 1
                fi
                '''

                echo "Waiting for Iris API to be healthy..."
                sh '''
                ELAPSED=0
                while [ $ELAPSED -lt 60 ]; do
                    STATUS=$(docker exec iris_api_container curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/health || echo 000)
                    if [ "$STATUS" -eq 200 ]; then
                        echo "API is healthy!"
                        break
                    else
                        echo "Waiting for API... ($ELAPSED sec)"
                        sleep 2
                        ELAPSED=$((ELAPSED+2))
                    fi
                done
                if [ "$STATUS" -ne 200 ]; then
                    echo "API health check failed."
                    exit 1
                fi
                '''

                echo "Waiting for MLflow exporter to be accessible..."
                sh '''
                ELAPSED=0
                while [ $ELAPSED -lt 60 ]; do
                    if curl -s http://localhost:8001/metrics > /dev/null; then
                        echo "MLflow exporter is accessible!"
                        break
                    else
                        echo "Waiting for MLflow exporter... ($ELAPSED sec)"
                        sleep 2
                        ELAPSED=$((ELAPSED+2))
                    fi
                done
                if ! curl -s http://localhost:8001/metrics > /dev/null; then
                    echo "MLflow exporter check failed."
                    exit 1
                fi
                '''
            }
        }

        stage('Train Model') {
            steps {
                echo "Training model in trainer container..."
                sh 'docker compose run --rm trainer'
            }
        }

        stage('Collect Artifacts') {
            steps {
                echo "Collecting MLflow artifacts..."
                sh 'mkdir -p artifacts'
                sh 'cp -r mlruns artifacts/'
            }
        }

        stage('Verify All Containers') {
            steps {
                echo "Verifying container statuses..."
                sh 'docker ps --format "table {{.Names}}\t{{.Status}}"'
            }
        }
    }

    post {
        success {
            echo "Archiving MLflow artifacts..."
            archiveArtifacts artifacts: 'artifacts/**', fingerprint: true
        }
        failure {
            echo "Pipeline failed. Check logs for errors."
            sh 'docker ps -a'
        }
    }
}

