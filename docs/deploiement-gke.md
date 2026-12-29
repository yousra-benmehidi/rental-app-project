# Déploiement sur Google Cloud (GKE)

Les mêmes manifestes `k8s/` tournent sur Minikube et sur GKE. Seuls changent la création du cluster, l'adresse publique et le certificat. Commandes à lancer depuis la racine du dépôt, dans Git Bash.

**Le cluster est facturé tant qu'il existe.** Le supprimer dès que les captures sont prises (étape 6).

## 1. Préparer gcloud (une seule fois)

```bash
winget install Google.CloudSDK        # puis rouvrir le terminal
gcloud auth login
gcloud config set project <id-du-projet>
gcloud components install gke-gcloud-auth-plugin
gcloud services enable container.googleapis.com
```

## 2. Créer le cluster

Deux nœuds `e2-standard-2` (2 CPU, 8 Go chacun), à Paris :

```bash
gcloud container clusters create immo --zone europe-west9-a --num-nodes 2 --machine-type e2-standard-2 --disk-size 30
gcloud container clusters get-credentials immo --zone europe-west9-a
kubectl config current-context        # doit commencer par gke_
```

## 3. Installer Istio et créer les Secrets

```bash
istioctl install --set profile=default -y
kubectl label namespace default istio-injection=enabled
kubectl apply -f k8s/security/
bash k8s/security/creer-secrets.sh
```

## 4. Limiter l'accès et créer le certificat

L'application n'a pas de connexion utilisateur : toute personne qui a l'adresse peut modifier les biens et lire les demandes de visite. L'accès est donc limité à notre adresse IP pendant les tests :

```bash
MON_IP="$(curl -s https://api.ipify.org)"
kubectl patch svc istio-ingressgateway -n istio-system -p "{\"spec\":{\"loadBalancerSourceRanges\":[\"$MON_IP/32\"]}}"

kubectl get svc istio-ingressgateway -n istio-system      # attendre EXTERNAL-IP
IP="$(kubectl get svc istio-ingressgateway -n istio-system -o jsonpath='{.status.loadBalancer.ingress[0].ip}')"
bash k8s/security/certificat-https.sh "$IP"
```

## 5. Déployer et tester

```bash
kubectl apply -f k8s/db/ -f k8s/redis/
kubectl rollout status statefulset/postgres
kubectl apply -f k8s/base/ -f k8s/istio/
kubectl get pods -w                   # attendre que tout soit Running, puis Ctrl+C

echo "https://$IP"
GATEWAY_URL="https://$IP" ./scenario.sh
```

Captures à prendre : le cluster dans la console Google Cloud, `kubectl get nodes,pods`, le service `istio-ingressgateway` avec son IP publique, le site sur cette IP et le résultat de `scenario.sh`.

## 6. Tout supprimer

Supprimer d'abord le disque et l'adresse publique, qui peuvent rester facturés après le cluster :

```bash
kubectl config current-context        # vérifier : gke_, pas minikube
kubectl delete statefulset postgres
kubectl delete pvc data-postgres-0
kubectl delete svc istio-ingressgateway -n istio-system
gcloud container clusters delete immo --zone europe-west9-a

gcloud compute disks list             # doit être vide
gcloud compute forwarding-rules list  # doit être vide
kubectl config use-context minikube
```
