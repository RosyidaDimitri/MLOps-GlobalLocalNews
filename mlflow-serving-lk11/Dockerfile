FROM python:3.11.16-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install Python dependencies
COPY mlflow-serving-lk11/requirements.txt ./requirements.txt

RUN pip install --no-cache-dir -r requirements.txt

# Copy LK-11 application
COPY mlflow-serving-lk11/app.py ./app.py
COPY mlflow-serving-lk11/drift_detector.py ./drift_detector.py
COPY mlflow-serving-lk11/baseline.json ./baseline.json

# Copy trained model from LK-10
COPY mlflow-dockerfile-lk10/model_dir/ /opt/ml/model/

# Configure model and baseline paths
ENV MODEL_PATH=/opt/ml/model
ENV BASELINE_PATH=/app/baseline.json

# Internal application port
EXPOSE 8080

# Start FastAPI application
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8080"]
