# Machine learning en production I : intégrer un modèle dans un backend

Modèle : régression linéaire (scikit-learn) qui prédit le prix d'une maison à partir de
`size` (m²), `nb_rooms` (nombre de chambres) et `garden` (0/1).

## Structure

| Fichier | Rôle |
|---|---|
| `train_model.py`, `houses.csv` | Fournis par le formateur : entraînement → `regression.joblib` |
| `model_app.py` | Exercice 3 : application Streamlit |
| `main.py` | Exercice 4 : service web FastAPI (`GET /predict`, `POST /predict`) |
| `client.py` | Tests du service avec `requests` |
| `Dockerfile`, `.dockerignore` | Niveau 1 : image Docker |
| `.github/workflows/ci-cd.yml` | Niveau 3 : pipeline CI/CD |

## Exercice 3 — Streamlit

```bash
pip install streamlit scikit-learn pandas joblib
python train_model.py            # crée regression.joblib
streamlit run model_app.py       # http://localhost:8501
```

## Exercice 4 — Service web

### Niveau 0 — machine locale

```bash
pip install -r requirements.txt requests
python train_model.py
uvicorn main:app --reload        # http://127.0.0.1:8000/docs
```

- `GET /predict` → `{"y_pred": 2}` (préambule)
- `POST /predict` avec le payload `{"size": 120, "nb_rooms": 3, "garden": 1}` → `{"y_pred": 289962.49...}`

Tests :
- navigateur : http://127.0.0.1:8000/predict et l'interface Swagger http://127.0.0.1:8000/docs
- client HTTP graphique (Postman / Insomnia) : POST `http://127.0.0.1:8000/predict`, body JSON ci-dessus
- Python : `python client.py`
- curl : `curl -X POST http://127.0.0.1:8000/predict -H "Content-Type: application/json" -d '{"size":120,"nb_rooms":3,"garden":1}'`

Les entrées sont validées par Pydantic (ex. `garden: 5` → erreur 422).

### Niveau 0.5 — machine distante (sans Docker)

VM de la classe : `ubuntu@20.86.80.79` (Azure, partagée par tous les étudiants → tout est préfixé `mk`,
et choisir un port libre si 8042 est déjà pris : `docker ps` / `ss -ltn`).

```bash
ssh ubuntu@<IP_VM>                       # mot de passe fourni par le formateur
mkdir -p ~/mk && exit                    # dossier à mes initiales (Mohamad Khobaiz)
scp -r main.py train_model.py houses.csv requirements.txt ubuntu@<IP_VM>:~/mk/
ssh ubuntu@<IP_VM>
cd ~/mk && pip install -r requirements.txt && python3 train_model.py
uvicorn main:app --host 0.0.0.0 --port 8042   # 0.0.0.0 = toutes les IP entrantes acceptées
```

Puis depuis ma machine (et celle d'un collègue) : `python client.py http://<IP_VM>:8042`

### Niveau 1 — Docker en local

```bash
docker build -t house-price-api .
docker run -d --name house-price-api -p 8042:8000 house-price-api
python client.py http://127.0.0.1:8042
```

Le modèle est ré-entraîné pendant le `docker build`, ce qui garantit que le `.joblib`
est compatible avec la version de scikit-learn de l'image.

### Niveau 2 — Docker sur la VM cloud

```bash
ssh ubuntu@<IP_VM>
mkdir -p /home/ubuntu/mk && cd /home/ubuntu/mk
git clone <URL_DU_REPO> .                 # ou scp
docker build -t house-price-api .
docker run -d --name mk-house-price-api --restart unless-stopped -p 8042:8000 house-price-api
docker ps                                 # vérifier que le conteneur tourne
```

### Résultats sur la VM de la classe (`ubuntu@20.19.81.140`)

| Niveau | Ce qui tourne sur la VM | Résultat |
|---|---|---|
| 0.5 | `~/mk` : venv + `uvicorn main:app --host 0.0.0.0 --port 8041` | `POST /predict` → `{"y_pred": 289962.49}` |
| 2 | `~/mk/web-service` (git clone) → `docker build` + `docker run -p 8042:8000` | `POST /predict` → `{"y_pred": 289962.49}` |
| 3 | GitHub Actions : build + push `mhmk277/house-price-api` sur Docker Hub, puis SSH → `docker pull` → conteneur `mk-house-price-api` | pipeline vert, conteneur à jour, `POST /predict` OK |

Les ports 8041/8042 ne sont pas ouverts dans le pare-feu Azure de la VM : les tests depuis un
autre poste passent par un tunnel SSH, par exemple
`ssh -N -L 18042:localhost:8042 ubuntu@20.19.81.140` puis `python client.py http://127.0.0.1:18042`.

### Tests préalables sur une « fausse VM » locale

L'IP de la VM du formateur n'étant pas disponible, les niveaux 0.5 et 2 ont été validés sur une
VM simulée : un conteneur Ubuntu 24.04 avec serveur SSH (`ubuntu@localhost`, port 2222, accès par clé)
et son propre Docker (Docker-in-Docker).

| Niveau | Ce qui a été fait sur la fausse VM | Résultat |
|---|---|---|
| 0.5 | `scp` du code dans `~/mk`, venv + `pip install`, `uvicorn --host 0.0.0.0 --port 8041` | `POST /predict` → `{"y_pred": 289962.49}` |
| 2 | `git clone` du repo dans `/home/ubuntu/mk`, `docker build`, `docker run -p 8042:8000` | `POST /predict` → `{"y_pred": 289962.49}` |
| 3 (CD) | Script de déploiement du workflow exécuté par SSH (remplacement du conteneur + `docker image prune`) | service redémarré et fonctionnel |

Pour passer sur la vraie VM : remplacer `-p 2222 ubuntu@localhost` par `ubuntu@<IP_VM>` et renseigner
les secrets `VM_HOST`, `VM_USER`, `VM_PASSWORD`. Le code ne change pas.

### Niveau 3 — CI/CD (GitHub Actions)

Fichier : `.github/workflows/ci-cd.yml`

- **CI** : à chaque push sur `main`, build de l'image et push sur Docker Hub
  (`<user>/house-price-api:latest` et `:<sha du commit>`).
- **CD** : après la CI, connexion SSH à la VM de production, `docker pull` de la nouvelle
  image puis redémarrage du conteneur → le modèle en production est mis à jour.

Aucun secret dans le YAML. À configurer dans *Settings → Secrets and variables → Actions* :

| Secret | Valeur |
|---|---|
| `DOCKERHUB_USERNAME` | identifiant Docker Hub |
| `DOCKERHUB_TOKEN` | access token Docker Hub |
| `VM_HOST` | IP de la VM |
| `VM_USER` | `ubuntu` |
| `VM_PASSWORD` | mot de passe SSH de la VM (ou `VM_SSH_KEY` avec `key:`) |
| `VM_PORT_APP` | optionnel, port exposé (défaut 8042) |
