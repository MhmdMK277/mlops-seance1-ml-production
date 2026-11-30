"""Exercice 4 - Service web FastAPI qui sert le modèle de prédiction du prix des maisons.

Lancement local :
    uvicorn main:app --reload                     # http://127.0.0.1:8000/docs
Lancement sur une machine distante (toutes les IP entrantes acceptées) :
    uvicorn main:app --host 0.0.0.0 --port 8042
"""
from pathlib import Path

import joblib
from fastapi import FastAPI
from pydantic import BaseModel, Field

MODEL_PATH = Path(__file__).parent / "regression.joblib"

app = FastAPI(title="API de prédiction du prix des maisons")

# Le modèle est chargé une seule fois, au démarrage du serveur
model = joblib.load(MODEL_PATH)


class House(BaseModel):
    """Payload attendu par POST /predict : les features du modèle."""

    size: float = Field(..., gt=0, description="Taille en m²", examples=[120.0])
    nb_rooms: int = Field(..., ge=0, description="Nombre de chambres", examples=[3])
    garden: int = Field(..., ge=0, le=1, description="Jardin : 0 = non, 1 = oui", examples=[1])


@app.get("/")
def root():
    return {"status": "ok", "message": "Utilisez POST /predict (voir /docs)"}


# Niveau 0 - étape 1 (préambule) : endpoint GET qui renvoie une prédiction fixe
@app.get("/predict")
def predict_get():
    return {"y_pred": 2}


# Niveau 0 - étapes 3 et 4 : endpoint POST qui utilise le vrai modèle
@app.post("/predict")
def predict(house: House):
    features = [[house.size, house.nb_rooms, house.garden]]
    y_pred = float(model.predict(features)[0])
    return {"y_pred": y_pred}
