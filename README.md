# Rental App : plateforme immobilière en microservices

Application de vente et de location de biens, en microservices Python (Django) déployés avec Docker, Kubernetes et Istio.
Projet de programmation distribuée, Master MLSD, Université Paris Cité.

## Prérequis

Git, Docker Desktop, kubectl, Minikube et istioctl (Windows : `winget install Istio.Istio`).

## Première installation

Depuis la racine du dépôt, avec Docker Desktop démarré :

```bash
minikube start --driver=docker --cpus=4 --memory=4096

istioctl install --set profile=demo -y
kubectl label namespace default istio-injection=enabled

# Créer les Secrets : voir la section « Base de données PostgreSQL et Secrets » plus bas

kubectl apply -f k8s/security/   # en premier : les pods utilisent ces ServiceAccounts
kubectl apply -f k8s/db/
kubectl apply -f k8s/redis/
kubectl apply -f k8s/base/
kubectl apply -f k8s/istio/
```

## Lancer le projet

```bash
minikube start
kubectl get pods      # attendre que tout soit Running (2/2, et 3/3 pour notifications)
minikube tunnel       # à laisser ouvert dans un second terminal
```

L'API répond sur <http://127.0.0.1/api/biens>. Pour arrêter : `minikube stop`.

## Gateway

Istio (`k8s/istio/`) est la gateway active. Alternative Ingress NGINX, sur <http://localhost:8080/api/biens> :

```bash
minikube addons enable ingress
kubectl apply -f k8s/gateway/
kubectl port-forward -n ingress-nginx svc/ingress-nginx-controller 8080:80
```

## Base de données PostgreSQL et Secrets

Une seule instance PostgreSQL 16 tourne dans le cluster (StatefulSet, volume persistant de 1 Go, manifestes dans `k8s/db/`).
Elle contient **une base par service**, chacune avec son propre utilisateur :

| Service | Base | Utilisateur |
| --- | --- | --- |
| Biens | `biens_db` | `biens_user` |
| Visites | `visites_db` | `visites_user` |
| Notifications | `notifications_db` | `notifications_user` |

Les services ne lisent jamais la base d'un autre : ils communiquent par leurs API et par Redis.

### Créer les Secrets (aucun mot de passe n'est dans Git)

À faire **avant** `kubectl apply -f k8s/db/`. Remplacer les valeurs `<...>` par de vrais mots de passe.
Le mot de passe d'un utilisateur dans `DATABASE_URL` doit être le même que dans `postgres-secret`.

```bash
kubectl create secret generic postgres-secret "--from-literal=POSTGRES_USER=postgres" "--from-literal=POSTGRES_PASSWORD=<mdp-admin>" "--from-literal=BIENS_DB_PASSWORD=<mdp-biens>" "--from-literal=VISITES_DB_PASSWORD=<mdp-visites>" "--from-literal=NOTIFICATIONS_DB_PASSWORD=<mdp-notifications>"

kubectl create secret generic biens-secret "--from-literal=SECRET_KEY=<chaine-aleatoire>" "--from-literal=DATABASE_URL=postgres://biens_user:<mdp-biens>@postgres:5432/biens_db"
kubectl create secret generic visites-secret "--from-literal=SECRET_KEY=<chaine-aleatoire>" "--from-literal=DATABASE_URL=postgres://visites_user:<mdp-visites>@postgres:5432/visites_db"
kubectl create secret generic notifications-secret "--from-literal=SECRET_KEY=<chaine-aleatoire>" "--from-literal=DATABASE_URL=postgres://notifications_user:<mdp-notifications>@postgres:5432/notifications_db"
```

Les mots de passe ne sont appliqués par PostgreSQL qu'à la **première** création du volume. Pour les changer ensuite **sans perdre les données**, les modifier dans PostgreSQL puis mettre à jour les Secrets et redémarrer les services :

```bash
kubectl exec postgres-0 -- psql -U postgres -c "ALTER ROLE biens_user PASSWORD '<nouveau-mdp-biens>';"
# idem pour visites_user, notifications_user et postgres
# puis recréer les Secrets (mêmes commandes qu'au-dessus, avec "--dry-run=client -o yaml | kubectl apply -f -")
kubectl rollout restart deploy/biens deploy/visites deploy/notifications
```

Générer des mots de passe aléatoires : `python -c "import secrets; print(secrets.token_hex(16))"`.

### Vérifier la persistance

```bash
kubectl delete pod postgres-0
kubectl get pods -w     # attendre postgres-0 en 1/1 Running
kubectl exec postgres-0 -- psql -U postgres -d visites_db -c "SELECT count(*) FROM visites_demandevisite;"
```

Le nombre de lignes reste identique : les données sont sur le volume, pas dans le pod. Captures dans `docs/screenshots/16-postgresql/`.

## Documentation

- [Contrat d'API](docs/api.md)
- [Captures d'écran par palier](docs/screenshots/)

## Équipe

Yousra Benmehidi et Sarah Aziri
