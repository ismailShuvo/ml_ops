import mlflow
import mlflow.sklearn
from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator
from sklearn.datasets import load_iris

app = FastAPI()

# Configure MLflow
MLFLOW_TRACKING_URI = "http://mlflow:5000"
mlflow.set_tracking_uri(MLFLOW_TRACKING_URI)

# Instrument the app for Prometheus BEFORE the app starts
Instrumentator().instrument(app).expose(app)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/predict")
def predict(sepal_length: float, sepal_width: float, petal_length: float, petal_width: float):
    # Get latest run
    client = mlflow.tracking.MlflowClient()
    exp = client.get_experiment_by_name("iris-exp")
    runs = client.search_runs(exp.experiment_id, order_by=["attributes.start_time DESC"], max_results=1)

    run_id = runs[0].info.run_id
    model_uri = f"runs:/{run_id}/model"

    model = mlflow.sklearn.load_model(model_uri)
    prediction = model.predict([[sepal_length, sepal_width, petal_length, petal_width]])

    return {"prediction": int(prediction[0])}

