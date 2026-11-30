# Machine learning en production I : intégrer un modèle dans un backend

Modèle : régression linéaire (scikit-learn) qui prédit le prix d'une maison à partir de
`size`, `nb_rooms` et `garden`.

| Fichier | Rôle |
|---|---|
| `train_model.py`, `houses.csv` | Fournis par le formateur : entraînement → `regression.joblib` |
| `model_app.py` | Exercice 3 : application Streamlit |
| `main.py` | Exercice 4 : service web FastAPI, `POST /predict` |
| `client.py` | Test du service avec `requests` |
| `Dockerfile` | Niveau 1 : image Docker |
| `.github/workflows/ci-cd.yml` | Niveau 3 : pipeline CI/CD |

## Exercice 3 — Streamlit

```bash
python train_model.py            # crée regression.joblib
streamlit run model_app.py
```

## Exercice 4 — Service web

### Niveau 0 — machine locale

```bash
pip install -r requirements.txt
python train_model.py
uvicorn main:app --reload
python client.py                 # POST /predict {"size":120,"nb_rooms":3,"garden":1} -> {"y_pred": 289962.49...}
```

### Niveau 0.5 — machine distante

```bash
ssh ubuntu@20.19.81.140
mkdir ~/mk                                       # dossier à mes initiales
scp main.py train_model.py houses.csv requirements.txt ubuntu@20.19.81.140:~/mk/
cd ~/mk && python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python train_model.py
.venv/bin/uvicorn main:app --host 0.0.0.0 --port 8041
```

### Niveau 1 — Docker en local

```bash
docker build -t house-price-api .
docker run -p 8042:8000 house-price-api
python client.py http://127.0.0.1:8042
```

### Niveau 2 — Docker sur la VM

```bash
cd /home/ubuntu/mk && git clone https://github.com/MhmdMK277/mlops-seance1-ml-production.git web-service
cd web-service && docker build -t mk-house-price-api .
docker run -d --name mk-house-price-api -p 8042:8000 mk-house-price-api
```

Remarque : les ports 8041 et 8042 ne sont pas joignables depuis l'extérieur (pare-feu Azure de la VM) ;
les tests depuis un autre poste ont été faits via un tunnel SSH :
`ssh -N -L 18042:localhost:8042 ubuntu@20.19.81.140` puis `python client.py http://127.0.0.1:18042`.

### Niveau 3 — CI/CD

- **CI** : à chaque push sur `main`, build de l'image et push sur Docker Hub (`mhmk277/house-price-api:latest`).
- **CD** : connexion SSH à la VM, `docker pull` de l'image et redémarrage du conteneur `mk-house-price-api`.

Aucun secret dans le YAML : `DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`, `VM_HOST`, `VM_USER`, `VM_PASSWORD`
sont des secrets GitHub Actions.
