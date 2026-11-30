"""Exercice 4 - Service web FastAPI qui sert le modèle de prédiction du prix des maisons.

Lancement local :
    uvicorn main:app --reload
Lancement sur une machine distante (toutes les IP entrantes acceptées) :
    uvicorn main:app --host 0.0.0.0 --port 8041
"""
import joblib
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

# Chargement du modèle généré par train_model.py
model = joblib.load("regression.joblib")


class House(BaseModel):
    """Payload de la requête POST : les features du modèle."""

    size: float
    nb_rooms: int
    garden: int


# Niveau 0 : l'endpoint GET /predict ({"y_pred": 2}) a été transformé en POST (étape 3),
# puis branché sur le modèle de prédiction des prix des maisons (étape 4)
@app.post("/predict")
def predict(house: House):
    y_pred = model.predict([[house.size, house.nb_rooms, house.garden]])[0]
    return {"y_pred": float(y_pred)}
