# Niveau 1 - Image Docker du service web de prédiction
FROM python:3.12-slim

WORKDIR /app

# Dépendances d'abord (meilleure utilisation du cache Docker)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Code + données, puis entraînement du modèle DANS l'image :
# le fichier .joblib est ainsi toujours compatible avec la version de scikit-learn installée
COPY train_model.py houses.csv main.py ./
RUN python train_model.py

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
