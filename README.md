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
bash k8s/security/certificat-https.sh   # certificat HTTPS de la gateway (Git Bash sous Windows)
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

Le site répond sur <https://localhost> et l'API sur <https://localhost/api/biens>. Le certificat est auto-signé : le navigateur affiche un avertissement à accepter. Pour arrêter : `minikube stop`.

`./scenario.sh` rejoue le scénario complet à travers la gateway.

## Gateway

Istio (`k8s/istio/`) est la gateway active. Alternative Ingress NGINX, sur <http://localhost:8080/api/biens> :

```bash
minikube addons enable ingress
kubectl apply -f k8s/gateway/
kubectl port-forward -n ingress-nginx svc/ingress-nginx-controller 8080:80
```

Cette alternative ne marche plus avec le mTLS strict, car NGINX n'est pas dans le mesh. Pour la montrer, retirer d'abord `k8s/istio/peer-authentication.yaml` et `k8s/istio/authorization-policies.yaml` avec `kubectl delete -f`.

## Sécurité du réseau

- **HTTPS** : la gateway chiffre le trafic avec le navigateur, et `http://` est redirigé vers `https://`.
- **mTLS strict** (`k8s/istio/peer-authentication.yaml`) : les pods refusent tout trafic non chiffré ou venant d'un pod hors du mesh.
- **AuthorizationPolicy** (`k8s/istio/authorization-policies.yaml`) : tout est interdit sauf ces appels, vérifiés par le ServiceAccount de l'appelant :

| Destination | Appelants autorisés |
| --- | --- |
| Biens | gateway ; Visites (`GET /biens/...` seulement) |
| Visites | gateway (lecture et création) |
| Notifications | gateway (lecture seule) |
| Front end | gateway |
| PostgreSQL | Biens, Visites, Notifications |
| Redis | Visites, Notifications |

Vérifier :

```bash
# Pod hors du mesh : connexion coupée (mTLS strict)
kubectl run hors-mesh --rm -i --restart=Never --image=curlimages/curl:8.11.1 --labels=sidecar.istio.io/inject=false -- -sS -m 5 http://biens:8000/biens

# Visites peut lire un bien, mais pas appeler Notifications (403)
kubectl exec deploy/visites -c visites -- python -c "import httpx; print(httpx.get('http://biens:8000/biens/1').status_code, httpx.get('http://notifications:8000/notifications').status_code)"
```

## Scans de sécurité

Images avec [Trivy](https://trivy.dev), cluster avec [Kubescape](https://github.com/kubescape/kubescape/releases) (référentiels NSA et MITRE) :

```bash
docker run --rm aquasec/trivy:0.77.0 image --scanners vuln --ignore-unfixed youssbenm/immo-biens:1.1
docker run --rm aquasec/trivy:0.77.0 image --scanners vuln --ignore-unfixed youssbenm/immo-notifications:1.1

kubescape scan framework nsa,mitre --include-namespaces default --keep-local
```

Résultats du 29 décembre 2026 :

| Scan | Avant | Après | Correction |
| --- | --- | --- | --- |
| Biens, failles corrigeables | 13 (1 critique, 1 haute) | 0 | Django 6.1.4, pip retiré de l'image (1.1) |
| Notifications, failles corrigeables | 13 (1 critique, 1 haute) | 0 | idem |
| Kubescape, score global | 64 % | 70 % | PostgreSQL non-root et limité, `capabilities` retirées, `seccomp` activé |

Il reste 235 failles par image dans les paquets Debian de `python:3.12-slim`, dont 53 hautes et aucune critique : aucun correctif n'est encore publié.
Pour Kubescape, il reste surtout les systèmes de fichiers en écriture, l'absence de NetworkPolicy et les rôles internes de Kubernetes et d'Istio.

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
- [Déploiement sur Google Cloud](docs/deploiement-gke.md)
- [Captures d'écran par palier](docs/screenshots/)

## Équipe

Yousra Benmehidi et Sarah Aziri
