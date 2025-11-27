import mlflow
import mlflow.sklearn
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from sklearn.ensemble import RandomForestClassifier
from mlflow.models.signature import infer_signature
import os

# ==============================
# MLflow Setup
# ==============================
MLFLOW_URI = os.getenv("MLFLOW_TRACKING_URI", "http://mlflow:5000")

mlflow.set_tracking_uri(MLFLOW_URI)
mlflow.set_experiment("iris-exp")

# ==============================
# Load Data
# ==============================
data = load_iris()
X = data.data
y = data.target

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# ==============================
# Model Training
# ==============================
model = RandomForestClassifier()
model.fit(X_train, y_train)

# ==============================
# Evaluation
# ==============================
pred = model.predict(X_test)

acc = accuracy_score(y_test, pred)
precision = precision_score(y_test, pred, average="macro")
recall = recall_score(y_test, pred, average="macro")
f1 = f1_score(y_test, pred, average="macro")

print("Accuracy:", acc)

# ==============================
# MLflow Logging
# ==============================
with mlflow.start_run() as run:

    # --- Log metrics ---
    mlflow.log_metric("accuracy", acc)
    mlflow.log_metric("precision", precision)
    mlflow.log_metric("recall", recall)
    mlflow.log_metric("f1_score", f1)

    # --- Signature & input example ---
    signature = infer_signature(X_train, model.predict(X_train))
    input_example = X_train[:1]

    # --- Log model with signature ---
    mlflow.sklearn.log_model(
        model,
        artifact_path="model",
        signature=signature,
        input_example=input_example
    )

    print(f"Model saved in run {run.info.run_id}")

