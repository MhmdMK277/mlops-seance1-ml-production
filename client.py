"""Niveau 0 - étapes 2 et 5 : tester le service web avec la bibliothèque requests.

Usage :
    python client.py                          # serveur local http://127.0.0.1:8000
    python client.py http://<ip-vm>:8042      # serveur distant
"""
import sys

import requests

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"

# GET (préambule)
r = requests.get(f"{BASE_URL}/predict", timeout=10)
print("GET  /predict ->", r.status_code, r.json())

# POST avec les features du modèle
payload = {"size": 120.0, "nb_rooms": 3, "garden": 1}
r = requests.post(f"{BASE_URL}/predict", json=payload, timeout=10)
print("POST /predict ->", r.status_code, payload, "=>", r.json())
