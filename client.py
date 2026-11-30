"""Niveau 0 - tester le service web avec la bibliothèque requests.

Usage :
    python client.py                          # serveur local http://127.0.0.1:8000
    python client.py http://<ip-vm>:<port>    # serveur distant
"""
import sys

import requests

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"

payload = {"size": 120, "nb_rooms": 3, "garden": 1}
r = requests.post(f"{BASE_URL}/predict", json=payload)
print(r.status_code, r.json())
