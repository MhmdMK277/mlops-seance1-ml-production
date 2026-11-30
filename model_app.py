"""Exercice 3 - Utiliser un modèle de ML dans Streamlit.

Lancement :
    python train_model.py          # génère regression.joblib
    streamlit run model_app.py
"""
import joblib
import streamlit as st

# 4. Chargement du modèle entraîné par train_model.py
model = joblib.load("regression.joblib")

st.title("Prédiction du prix d'une maison")

# 5. Trois champs de formulaire : taille, nombre de chambres, jardin
size = st.number_input("Taille (m²)", min_value=0.0, value=100.0, step=1.0)
nb_rooms = st.number_input("Nombre de chambres", min_value=0, value=2, step=1)
garden = st.number_input("Jardin (0 = non, 1 = oui)", min_value=0, max_value=1, value=0, step=1)

# 6. On transmet les informations au modèle et on affiche la prédiction
# (l'ordre des features doit être celui de l'entraînement : size, nb_rooms, garden)
prediction = model.predict([[size, nb_rooms, garden]])[0]

st.write(f"Prix prédit : {prediction:,.0f} €")
