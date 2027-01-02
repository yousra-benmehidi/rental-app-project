# Rental App : vente et location de biens en microservices

**Projet de programmation distribuée, Master MLSD, Université Paris Cité**
Yousra Benmehidi et Sarah Aziri · Janvier 2027
Dépôt : <https://github.com/yousra-benmehidi/rental-app-project>

## 1. Le projet

L'application permet de consulter des biens à vendre ou à louer et de demander une visite. Le scénario que nous suivons est celui de Dina, qui cherche un appartement :

1. elle liste les biens et filtre par transaction, ville ou prix ;
2. elle ouvre le détail d'un bien ;
3. elle demande une visite (nom, téléphone, email, date souhaitée, message) ;
4. le service Visites vérifie auprès de Biens que le bien existe et qu'il est disponible, puis enregistre la demande ;
5. Visites publie un événement `visite_demandee` dans Redis ;
6. Notifications lit cet événement, rédige un récapitulatif pour le vendeur et l'enregistre (envoi simulé).

### Architecture

```mermaid
flowchart TD
    U[Navigateur] -->|HTTPS| G[Gateway Istio]
    G -->|/| F[Front end React]
    G -->|/api/biens| B[Biens]
    G -->|/api/visites| V[Visites]
    G -->|/api/notifications| N[Notifications]
    V -->|REST| B
    V -->|RPUSH| R[(Redis)]
    R -->|BLMOVE| N
    B --> P[(PostgreSQL<br/>biens_db, visites_db, notifications_db)]
    V --> P
    N --> P
```

| Composant | Rôle | Image |
| --- | --- | --- |
| Biens | Catalogue des biens | `youssbenm/immo-biens:1.1` |
| Visites | Demandes de visite | `sarahaziri/immo-visites:1.7` |
| Notifications | Récapitulatifs au vendeur | `youssbenm/immo-notifications:1.1` |
| Front end | Interface web (React, servi par nginx) | `sarahaziri/immo-frontend:1.1` |
| PostgreSQL | Une instance, une base par service | `postgres:16` |
| Redis | Listes d'événements | `redis:7-alpine` |

**Technologies :** Python 3.12, Django et Django REST Framework (un projet par service), Gunicorn, Swagger (drf-spectacular), httpx, Redis, PostgreSQL, Docker, Kubernetes (Minikube), Istio.

**Choix principaux :**

- Chaque service a sa propre base et ne lit jamais celle d'un autre.
- Visites interroge Biens en REST, car il a besoin de la réponse avant d'accepter la demande.
- Visites prévient Notifications par un événement, car l'envoi peut se faire plus tard.

### Règles métier

- Un bien est soit en `vente`, soit en `location`. `prix` est un prix total dans le premier cas, un loyer mensuel dans le second.
- Le statut `vendu` n'est permis que pour une vente, `loue` que pour une location.
- Une demande de visite est refusée si le bien n'existe pas (404), n'est pas disponible (409) ou si la date n'est pas dans le futur (400).
- Si Biens ne répond pas en 3 secondes, Visites renvoie 503.

Le contrat complet des API et de l'événement est dans [`docs/api.md`](../api.md). Les trois services ont des tests pytest : 80 tests, tous réussis (26 pour Biens, 13 pour Visites, 41 pour Notifications).

## 2. Les paliers

### Mise en place

![Nœud Minikube prêt](../screenshots/00-etape-0/Nodes.png)

### 10/20 : un service sur Kubernetes

Le service Biens expose la liste filtrable, le détail, la gestion des biens et le changement de statut. Son image (`python:3.12-slim`, utilisateur non-root) est publiée sur Docker Hub, puis déployée avec un Deployment et un Service. Les sondes *readiness* et *liveness* appellent `/health`.

![Image Biens sur Docker Hub](../screenshots/10-biens-minikube/dockerhub.png)

![Pod et service Biens](../screenshots/10-biens-minikube/pods.png)

![Documentation Swagger de Biens](../screenshots/10-biens-minikube/swaggerbiens.png)

![Liste des biens](../screenshots/10-biens-minikube/listebiens.png)

![Saisie des filtres : locations disponibles à Paris](../screenshots/10-biens-minikube/filtre.png)

![Résultat filtré](../screenshots/10-biens-minikube/filtreresults.png)

### 12/20 : la gateway

Nous avons d'abord utilisé un Ingress NGINX, puis une `Gateway` et un `VirtualService` Istio, qui constituent aujourd'hui l'entrée active. La gateway retire le préfixe `/api` avant de transmettre la requête au service.

![Ingress NGINX](../screenshots/12-gateway/Screenshot%202026-12-26%20182029.png)

![Gateway et VirtualService Istio](../screenshots/12-gateway/Screenshot%202026-12-26%20182418.png)

Ces captures datent d'avant l'activation de HTTPS.

### 14/20 : deux services reliés en REST

Visites appelle Biens par son nom DNS dans le cluster (`BIENS_URL=http://biens:8000`). Les deux pods sont dans le service mesh. Les demandes de visite peuvent être créées et lues, mais ni modifiées ni supprimées (405).

![Tous les pods avec leur sidecar](../screenshots/14-services-lies/pods.png)

Le script `./scenario.sh` montre une demande acceptée (201) et les refus : bien inconnu (404), date passée (400) et bien déjà loué (409).

![Demande acceptée et demandes refusées](../screenshots/14-services-lies/scenario.png)

### 15/20 : événements Redis

Visites ajoute l'événement à la liste `visites:evenements` (`RPUSH`). Notifications le déplace dans `notifications:en_cours` (`BLMOVE`), crée la notification, puis le retire (`LREM`).

Cette organisation apporte les garanties suivantes :

- si Notifications est arrêté, les événements attendent dans Redis ;
- un événement interrompu en cours de traitement est repris au redémarrage ;
- un événement reçu deux fois ne crée qu'une notification ;
- un événement invalide est mis de côté dans `notifications:rejets`.

Dans le pod Notifications, l'API et le lecteur d'événements sont deux conteneurs de la même image.

**Essais en local.** Dans les captures de cette partie et de la suivante, les événements sont déposés à la main avec `redis-cli`.

![Commandes de liste Redis](../screenshots/15-evenements/notifications.png)

![Événement en attente](../screenshots/15-evenements/evenement-en-attente.png)

![Événements traités, dont un rejeté](../screenshots/15-evenements/evenement-traite.png)

**Dans le cluster.** Notifications est arrêté, l'événement attend, puis il est traité au redémarrage.

![Notifications arrêté, événement en attente](../screenshots/15-evenements/k8s-evenement-en-attente.png)

![Redémarrage et traitement](../screenshots/15-evenements/k8s-evenement-traite.png)

![Historique des notifications à travers la gateway](../screenshots/15-evenements/gateway-notifications.png)

**Scénario complet.** Ici la demande passe par Visites, qui publie l'événement, et Notifications crée la notification.

![Scénario complet à travers la gateway](../screenshots/15-evenements/scenario.png)

### 16/20 : base de données et persistance

PostgreSQL est déployé en StatefulSet avec un volume persistant de 1 Go. Un script d'initialisation, monté depuis une ConfigMap, crée trois bases et trois utilisateurs. Les mots de passe sont dans des Secrets Kubernetes, absents du dépôt.

![Pod PostgreSQL](../screenshots/16-postgresql/01-pod-postgres.png)

![Ressources PostgreSQL](../screenshots/16-postgresql/02-ressources-postgres.png)

![Les trois bases](../screenshots/16-postgresql/03-trois-bases.png)

![Volume persistant](../screenshots/16-postgresql/volume.png)

**Persistance.** Les demandes de visite sont toujours là après la suppression du pod PostgreSQL.

![Avant la suppression](../screenshots/16-postgresql/avant_la_suppression.png)

![Après la suppression](../screenshots/16-postgresql/après_suppression.png)

![Nombre de lignes après suppression](../screenshots/16-postgresql/04-persistance.png)

![Données des trois services](../screenshots/16-postgresql/persistance-3-services.png)

### 18/20 : sécurité

Les mesures et leurs preuves sont détaillées dans la section 3.

### 20/20 : cloud

Le déploiement sur Google Kubernetes Engine **n'est pas réalisé**. Un guide et un script de création des Secrets sont préparés sur la branche `cloud-gke`. Parmi les compléments du dernier palier, le front end React est en place.

**Le site, à travers la gateway.** Le certificat étant auto-signé, le navigateur affiche « Not secure ».

![Page d'accueil](../screenshots/20-cloud/home.png)

![Liste des biens](../screenshots/20-cloud/biens.png)

![Locations disponibles à Lyon](../screenshots/20-cloud/biensfiltre.png)

![Détail d'un bien](../screenshots/20-cloud/bien.png)

![Formulaire de demande de visite](../screenshots/20-cloud/visiteform.png)

![Confirmation de la demande](../screenshots/20-cloud/formsent.png)

## 3. Sécurité

### Comptes et droits (RBAC)

Chaque pod a son propre ServiceAccount, sans jeton d'accès à l'API Kubernetes. Un compte `lecteur` peut consulter les ressources, mais ni les modifier ni lire les Secrets.

![Un compte par pod](../screenshots/18-securite/rbac-comptes-pods.png)

![Vérification des droits](../screenshots/18-securite/rbac-droits.png)

![Secrets du cluster](../screenshots/18-securite/secrets-cluster.png)

### Réseau

- **HTTPS** sur la gateway avec un certificat auto-signé (TLS 1.2 au minimum), et redirection de HTTP vers HTTPS.
- **mTLS strict** entre les pods (`PeerAuthentication` en mode `STRICT`).
- **AuthorizationPolicy** : tout est interdit par défaut, sauf les appels suivants.

| Destination | Appelants autorisés |
| --- | --- |
| Biens | gateway ; Visites (`GET /biens/...` seulement) |
| Visites | gateway (lecture et création) |
| Notifications | gateway (lecture seule) |
| Front end | gateway |
| PostgreSQL | Biens, Visites, Notifications |
| Redis | Visites, Notifications |

**mTLS strict et règles d'accès appliqués.**

![PeerAuthentication STRICT et AuthorizationPolicy](../screenshots/18-securite/mTLS.png)

**Un pod hors du mesh est rejeté** (`Connection reset by peer`).

![Pod hors du mesh rejeté](../screenshots/18-securite/outsidePod.png)

**Visites peut lire un bien (200), mais pas appeler Notifications (403).**

![Appel autorisé et appel refusé](../screenshots/18-securite/restriction.png)

**HTTP est redirigé vers HTTPS** (301), puis la requête aboutit (200).

![Redirection HTTPS](../screenshots/18-securite/HTTPS.png)

### Conteneurs

Les conteneurs s'exécutent sans droits root, avec des limites de CPU et de mémoire, le profil `seccomp` par défaut, sans élévation de privilèges et sans capacités Linux.

### Compte Docker Hub

Les captures montrent l'authentification à deux facteurs et les jetons d'accès personnels.

![Authentification à deux facteurs](../screenshots/18-securite/dockerhub-2fa.png)

![Jetons d'accès](../screenshots/18-securite/dockerhub-jetons.png)

### Scan des images (Trivy)

| Image | Avant | Après | Correction |
| --- | --- | --- | --- |
| Biens, failles corrigeables | 13 (1 critique, 1 haute) | 0 | Django 6.1.4, pip retiré de l'image |
| Notifications, failles corrigeables | 13 (1 critique, 1 haute) | 0 | idem |
| Visites, paquet Django (hautes et critiques) | 2 (1 critique, 1 haute) | 0 | Django 6.1.4 (image 1.6) |
| Front end, hautes et critiques | 78 (3 critiques) | 0 | image nginx récente et `apk upgrade` (1.1) |

Les images Python gardent des failles dans les paquets Debian de `python:3.12-slim`, pour lesquelles aucun correctif n'était publié au moment du scan (53 de niveau haut sur Biens, Notifications et Visites).

![Visites avant correction](../screenshots/18-securite/trivy-visites-1.5-avant.png)

![Visites après correction](../screenshots/18-securite/trivy-visites-1.6-apres.png)

![Front end avant correction](../screenshots/18-securite/trivy-frontend-1.0-avant.png)

![Front end après correction](../screenshots/18-securite/trivy-frontend-1.1-apres.png)

### Scan du cluster (Kubescape, référentiels NSA et MITRE)

Le score global est passé de **64 % à 70 %** après avoir fait tourner PostgreSQL sans droits root, limité ses ressources, retiré les capacités et activé `seccomp`. Il reste surtout les systèmes de fichiers en écriture, l'absence de NetworkPolicy et les rôles internes de Kubernetes et d'Istio.

Ces scores datent du scan du 29 décembre 2026. Un nouveau scan, le 2 janvier 2027 sur un autre poste, le confirme avec **70,53 %** au global (NSA 68,42 ; MITRE 62,35) et aucune ressource en échec de niveau critique.

![Kubescape : lancement et scores](../screenshots/18-securite/Kubescape1.png)

![Kubescape : contrôles en échec](../screenshots/18-securite/Kubescape2.png)

![Kubescape : score global](../screenshots/18-securite/Kubescape3.png)

## 4. Répartition du travail

| Yousra Benmehidi | Sarah Aziri |
| --- | --- |
| Services Biens et Notifications | Service Visites et publication des événements |
| Déploiement de Biens, Notifications et Redis | PostgreSQL et persistance |
| Gateway (Ingress puis Istio) | Front end React |
| HTTPS, mTLS, AuthorizationPolicy | RBAC, Docker Hub (2FA, jetons) |
| Scans Trivy (Biens, Notifications) et Kubescape | Scans Trivy (Visites, front end) |

Pour lancer le projet, voir le [README](../../README.md).
