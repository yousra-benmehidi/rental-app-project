# Rental App : plateforme immobilière en microservices

Projet du module de programmation distribuée (Master MLSD, Université Paris Cité), réalisé en binôme.

Application immobilière de **vente et de location**, construite en **microservices Python (Django)** et déployée avec **Docker** et **Kubernetes** (Minikube, Istio).

## Scénario

Dina cherche un appartement :

1. Elle liste les biens et filtre par transaction (`vente` ou `location`), ville et prix.
2. Elle ouvre la fiche d'un bien.
3. Elle envoie une demande de visite (nom, téléphone, email, date souhaitée, message).
4. Le service **Visites** vérifie auprès de **Biens** que le bien existe et qu'il est `disponible`, puis enregistre la demande.
5. Le service **Visites** appelle **Notifications**, qui prépare un récapitulatif et l'envoie au vendeur.
6. Dina reçoit une confirmation.

## Architecture

```
Istio ingress gateway
  /api/biens        /api/visites        /api/notifications
       |                  |                      |
     Biens  <---------  Visites  ---------->  Notifications
       |                  |                      |
   biens_db          visites_db          notifications_db
        (une instance PostgreSQL, une base par service)
```

| Service | Rôle | Dossier |
| --- | --- | --- |
| Biens | Catalogue des biens à vendre ou à louer | `biens-service/` |
| Visites | Demandes de visite | `visites-service/` |
| Notifications | Récapitulatif envoyé au vendeur | `notifications-service/` |

Les services se parlent uniquement par leurs API REST. Le contrat complet est dans [`docs/api.md`](docs/api.md).

## Technologies

Python 3.12, Django, Django REST Framework, Gunicorn, PostgreSQL, Docker, Docker Hub, Kubernetes (Minikube), Istio, pytest-django.

## Prérequis

- Python 3.12
- Git
- Docker Desktop
- kubectl
- Minikube
- Un compte Docker Hub

## Lancer le projet

> À compléter au fur et à mesure des paliers.

### En local (un service)

```bash
cd biens-service
python manage.py migrate && python manage.py runserver 0.0.0.0:8000
```

### Sur Kubernetes (Minikube)

```bash
minikube start --driver=docker
kubectl apply -f k8s/base/
kubectl get pods,svc
```

### Rejouer le scénario complet

```bash
./scenario.sh
```

## Tests

```bash
pytest
```

## Captures d'écran

Les captures du rapport sont rangées par palier dans [`docs/screenshots/`](docs/screenshots/).

## Avancement

- [x] **Étape 0** : outils installés, dépôt créé
- [ ] **10/20** : service Biens dans Minikube, image sur Docker Hub
- [ ] **12/20** : gateway (Ingress, puis Istio)
- [ ] **14/20** : Visites et Notifications déployés et reliés
- [ ] **16/20** : PostgreSQL avec volume persistant
- [ ] **18/20** : sécurité (RBAC, mTLS, scan des images)
- [ ] **20/20** : déploiement dans le cloud

## Équipe

- Personne A : Yousra Benmhidi
- Personne B : Sarah Aziri
