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

kubectl create secret generic biens-secret "--from-literal=SECRET_KEY=<longue-chaine-aleatoire>"
kubectl create secret generic notifications-secret "--from-literal=SECRET_KEY=<autre-chaine-aleatoire>"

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

## Documentation

- [Contrat d'API](docs/api.md)
- [Captures d'écran par palier](docs/screenshots/)

## Équipe

Yousra Benmehidi et Sarah Aziri
