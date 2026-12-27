# Microservices immobilier – Plan des tâches du projet

Nov 14, 2026 · @youss

## Vue d'ensemble

On construit une application immobilière (vente et location) sous forme de trois microservices Python — **Biens**, **Visites**, **Notifications** — déployés sur Kubernetes, et on monte les paliers de notation un par un. Date limite de rendu pour le Master MLSD : Jan 3, 2027.

- **Personne A (Youss)** gère les services Biens et Notifications et la partie cluster : Docker Hub, manifestes Kubernetes, gateway, service mesh, Redis, cloud.
- **Personne B (binôme)** gère le service Visites (y compris la publication des événements) et la partie applicative : code base de données (ORM Django), RBAC et sécurité des images, envoi d'email réel et front end optionnel.
- Chacun relit les pull requests de l'autre, prend les captures d'écran au fur et à mesure, et fait ses propres Google labs (ils sont notés individuellement).

Chaque palier ci-dessous liste les tâches de A, de B et des deux, puis un critère « Terminé quand ». Ne commencez pas un palier avant que le critère du précédent soit validé : le premier critère de notation est l'intégration complète des technologies, donc un 14/20 qui marche vaut mieux qu'un 18/20 cassé.

Stack : Python 3.12, Django + Django REST Framework (un projet Django par service), Gunicorn, drf-spectacular pour Swagger, httpx pour les appels REST entre services, Redis pour les événements, ORM Django + migrations, pytest-django, Docker, Minikube, Istio, PostgreSQL. Optionnel : un front end React (ou templates Django), gRPC entre Visites et Biens.

## L'application (description affinée)

Un visiteur consulte des biens à vendre ou à louer, demande une visite, et le vendeur reçoit un récapitulatif de la demande.

### Scénario utilisateur — Dina cherche un appartement

1. Dina consulte la liste des biens et filtre par type de transaction (par exemple les locations seulement), par ville ou par prix.
2. Elle ouvre le détail d'un bien : titre, type, ville, surface, prix (prix total pour une vente, loyer mensuel pour une location), statut.
3. Elle remplit une demande de visite : nom, téléphone, email, date souhaitée, message.
4. Le service Visites vérifie auprès du service Biens que le bien existe et est encore disponible, puis enregistre la demande.
5. Visites publie un événement `visite_demandee` dans une liste Redis. Le service Notifications le lit, prépare un récapitulatif (bien, coordonnées du client, date, message) et l'envoie au vendeur.
6. Dina reçoit une confirmation que sa demande est bien partie.

### Règles métier

- Un bien a exactement une `transaction` : `vente` ou `location`. Jamais les deux.
- `prix` est un prix total pour une `vente` et un loyer mensuel pour une `location` ; l'API renvoie un `prix_label` (« 250 000 € » ou « 950 € / mois »).
- `statut` vaut `disponible`, `vendu` ou `loue`. `vendu` n'est autorisé que si `transaction = vente`, `loue` que si `transaction = location`.
- On ne peut demander une visite que pour un bien qui existe et qui est `disponible`, avec une date souhaitée dans le futur. Sinon Visites renvoie 404 ou 409.
- Les notifications sont d'abord simulées (affichées dans les logs et enregistrées en base). Un vrai canal email (SMTP) est ajouté ensuite, activé par un paramètre de config. WhatsApp est hors périmètre.

### Modèle de données

| Entité | Service | Champs |
| --- | --- | --- |
| Bien | Biens | id, titre, type (appartement, maison, studio, terrain), transaction (vente / location), ville, surface (m²), prix (€), statut, description, vendeur\_nom, vendeur\_email, created\_at |
| DemandeVisite | Visites | id, bien\_id, nom, telephone, email, date\_souhaitee, message, statut (en\_attente / envoyee / echec), created\_at |
| Notification | Notifications | id, visite\_id, destinataire, sujet, contenu, canal (simule / email), statut (envoyee / echec), sent\_at |

### Endpoints de l'API

| Service | Méthode + chemin | Rôle |
| --- | --- | --- |
| Biens | GET /biens?transaction=&ville=&statut=&prix\_max= | Lister et filtrer les biens |
| Biens | GET /biens/{id} | Détail d'un bien |
| Biens | POST /biens, PUT /biens/{id}, DELETE /biens/{id} | Gérer les biens |
| Biens | PATCH /biens/{id}/statut | Passer en vendu / loue / disponible (règle vérifiée) |
| Visites | POST /visites | Créer une demande (vérifie Biens, puis publie l'événement `visite_demandee`) |
| Visites | GET /visites, GET /visites/{id}, GET /biens/{id}/visites | Consulter les demandes |
| Notifications | GET /notifications | Historique des récapitulatifs envoyés |
| Tous | GET /health | Sonde liveness / readiness pour Kubernetes |

### Flux d'appels

La gateway route `/api/biens` vers Biens, `/api/visites` vers Visites et `/api/notifications` vers Notifications. Visites appelle Biens en REST (vérifier le bien), puis prévient Notifications par un événement dans Redis (envoyer le récapitulatif). Chaque service a sa propre base de données. On couvre ainsi les deux topologies des schémas du PDF : la gateway distribue vers plusieurs services, et les services communiquent entre eux, en REST et par événements.

## Étape 0 — Mise en place (avant le 10/20)

Objectif : un dépôt commun, les mêmes outils sur les deux machines, et des contrats d'API fixés pour pouvoir coder en parallèle.

**Les deux**

- [ ] Installer Python 3.12, Docker Desktop, kubectl, Minikube, Git ; vérifier que `minikube start` marche sur les deux PC
- [ ] Créer un compte Docker Hub chacun (ou une organisation commune) et fixer les noms d'images : `<user>/immo-biens`, `<user>/immo-visites`, `<user>/immo-notifications`
- [ ] Valider les contrats JSON à partir du tableau des endpoints (noms des champs, codes HTTP) et les figer dans `docs/api.md`
- [ ] Fixer les conventions : une branche par tâche, pull request relue par l'autre, messages de commit en anglais, `.env` jamais commité

**Personne A**

- [ ] Créer le dépôt GitHub (un par binôme, comme demandé dans le PDF) et inviter B
- [ ] Mettre en place l'arborescence :

```
immo-microservices/
  biens-service/          projet Django, tests/, Dockerfile, requirements.txt
  visites-service/
  notifications-service/
  frontend/               (optionnel)
  k8s/                    base/, gateway/, istio/, redis/, db/, security/
  docs/                   api.md, report/, screenshots/
  README.md
```

**Personne B**

- [ ] Écrire le squelette du README (description du projet, lancement en local, déploiement)
- [ ] Créer `docs/screenshots/` avec un sous-dossier par palier, et une checklist commune des captures à prendre (voir la dernière section)

## 10/20 — Un seul service en local sur Kubernetes

Objectif : le service Biens tourne dans Minikube à partir d'une image publiée sur Docker Hub. Référence : [charroux/kubernetes-minikube](https://github.com/charroux/kubernetes-minikube).

**Personne A — Service Biens**

- [ ] Coder Biens avec Django REST Framework : le modèle `Bien`, tous les endpoints Biens, les règles `vente`/`location` et `statut`, `GET /health`
- [ ] Stocker les données dans SQLite pour l'instant, avec une dizaine de biens d'exemple, ventes et locations mélangées
- [ ] Écrire des tests pytest : filtre par transaction, 404 sur un id inconnu, `loue` refusé sur un bien en `vente`
- [ ] Écrire le Dockerfile (`python:3.12-slim`, installation des dépendances, `gunicorn biens_project.wsgi:application --bind 0.0.0.0:8000`) et le `.dockerignore`
- [ ] Builder, lancer avec `docker run -p 8000:8000`, et tester via `/docs` (Swagger)

**Personne B — Docker Hub + Kubernetes**

- [ ] Tagger et pousser l'image Biens sur Docker Hub (`docker push <user>/immo-biens:1.0`)
- [ ] Écrire le Deployment dans `k8s/base/biens.yaml` : 1 réplica (à cause de SQLite, plus possible avec PostgreSQL), image Docker Hub, port 8000, sondes readiness et liveness sur `/health`
- [ ] Écrire le Service dans le même fichier (ClusterIP ou NodePort) et appliquer les deux avec `kubectl apply -f`
- [ ] Vérifier l'accès avec `minikube service biens` ou `kubectl port-forward`
- [ ] En parallèle : commencer à coder le service Visites selon le contrat figé, avec Biens simulé (mock)

**Terminé quand :** `kubectl get pods` montre les pods Biens en Running, et `GET /biens?transaction=location` ne renvoie que des locations via le service Kubernetes.

**Captures :** page du dépôt Docker Hub, `kubectl get pods,svc`, une réponse API filtrée.

## 12/20 — Ajouter une gateway

Objectif : depuis l'extérieur, on n'accède à Biens que par une gateway, sur `/api/biens`. Références : [routage Ingress](https://github.com/charroux/kubernetes-minikube#routing-rule-to-a-service-using-ingress), [charroux/servicemesh](https://github.com/charroux/servicemesh).

Conseil : sécuriser la note avec un Ingress d'abord (rapide), puis passer à une gateway Istio. Istio resservira au 14/20 et pour le mTLS au 18/20, donc l'effort n'est pas perdu.

**Personne A — Gateway**

- [ ] Solution rapide : `minikube addons enable ingress`, écrire `k8s/gateway/ingress.yaml` qui route `/api/biens` vers le service Biens, tester avec `curl`
- [ ] Installer Istio (`istioctl install --set profile=demo`) et activer l'injection des sidecars sur le namespace (`kubectl label namespace default istio-injection=enabled`)
- [ ] Écrire `k8s/istio/gateway.yaml` (`Gateway` Istio et `VirtualService` pour `/api/biens`)
- [ ] L'exposer avec `minikube tunnel` et tester via l'ingress gateway d'Istio
- [ ] Documenter les deux options dans le README (laquelle est active, comment passer de l'une à l'autre)

**Personne B — Service Visites (prépare le 14/20)**

- [ ] Finir Visites avec Django REST Framework : modèle `DemandeVisite`, endpoints, validation (email valide, date dans le futur, champs obligatoires)
- [ ] Appeler Biens avec httpx via son nom DNS Kubernetes (`http://biens:8000`), lu dans une variable d'environnement `BIENS_URL`
- [ ] Gérer les erreurs : 404 si le bien n'existe pas, 409 s'il n'est pas `disponible`, 503 avec timeout si Biens ne répond pas
- [ ] Tests avec Biens mocké (`respx` ou `pytest-httpx`), puis Dockerfile et push de `<user>/immo-visites:1.0`

**Terminé quand :** `curl http://<gateway>/api/biens` marche sans port-forward, et l'image Visites est sur Docker Hub.

**Captures :** le YAML Ingress ou Gateway + VirtualService appliqué, `kubectl get pods -n istio-system`, une requête passant par la gateway.

## 14/20 — Deuxième service, relié au premier en REST

Objectif : Visites tourne dans le cluster et vérifie les biens auprès de Biens, dans le service mesh : gateway → Visites → Biens. Références : [CodingWithKubernetes](https://github.com/charroux/CodingWithKubernetes), [servicemesh-kubernetes](https://github.com/charroux/servicemesh-kubernetes), [configuration complète d'une gateway](https://github.com/charroux/rentalservice/blob/main/k8s/base/istio-internal-gateway.yaml).

**Personne A — Déploiement et routage**

- [ ] Relire et appliquer les manifestes Deployment + Service de Visites (avec `BIENS_URL` en variable d'environnement ou dans une ConfigMap)
- [ ] Ajouter la route `/api/visites` au VirtualService de la gateway Istio
- [ ] Ajouter une gateway interne ou des DestinationRules pour le trafic entre services, en s'inspirant de l'exemple rentalservice
- [ ] Bonus mesh qui valent une capture : une politique de retry et de timeout sur l'appel Visites → Biens, et le tableau de bord Kiali avec le graphe des appels

**Personne B — Service Visites**

- [ ] Finir Visites, publier l'image et écrire `k8s/base/visites.yaml`
- [ ] Vérifier dans le cluster les réponses 404 (bien inconnu), 409 (bien non disponible) et 503 (Biens arrêté)

**Terminé quand :** un `POST /api/visites` via la gateway vérifie le bien auprès de Biens et enregistre la demande. Tant que Redis n'est pas en place, la demande peut avoir le statut `echec`.

**Captures :** les pods Biens et Visites en Running avec 2/2 conteneurs (sidecar), une demande acceptée, un refus 404 ou 409, le graphe Kiali si fait.

## 15/20 — Troisième service, relié par une liste d'événements (Redis)

Objectif : Visites ne contacte pas Notifications directement. Il dépose un événement dans une liste Redis, et Notifications le lit quand il est prêt. Références : [cours sur l'événementiel](https://github.com/charroux/EventDrivenArchitecture), [cours sur Redis](https://github.com/charroux/NoSQL).

L'intérêt à expliquer dans le rapport : si Notifications est arrêté, les demandes continuent d'être acceptées et les événements attendent dans Redis.

**Les deux — Définir l'événement**

- [ ] Valider l'événement `visite_demandee` : contenu, nom de la liste, gestion des erreurs (section « Événements » de `docs/api.md`)

**Personne A — Redis et service Notifications (récepteur)**

- [ ] Lancer Redis en local avec Docker : `docker run -d --name redis -p 6379:6379 redis:7-alpine`
- [ ] Tester l'événement à la main avec `redis-cli` (`RPUSH`, `LRANGE`, `LMOVE`, `LREM`), avant de coder
- [ ] Coder Notifications avec Django : `GET /notifications`, `GET /health`, et une commande Django qui lit les événements en continu
- [ ] Mode simulé : construire le récapitulatif, l'écrire dans les logs et l'enregistrer en base, statut `envoyee`
- [ ] Gérer un événement invalide, reçu deux fois, ou resté en cours après un arrêt
- [ ] Tests, Dockerfile, push de `<user>/immo-notifications:1.0`
- [ ] Écrire `k8s/redis/redis.yaml` (Deployment + Service) et `k8s/base/notifications.yaml`, avec `REDIS_URL`. L'API et la lecture des événements utilisent la même image, dans deux conteneurs du même pod ; tant qu'on est en SQLite, ils partagent le fichier de base par un volume
- [ ] Ajouter la route `/api/notifications` au VirtualService de la gateway Istio

**Personne B — Service Visites (émetteur)**

- [ ] Remplacer l'appel REST à Notifications par la publication de `visite_demandee` dans Redis (`REDIS_URL`), après l'enregistrement de la demande
- [ ] Si Redis est injoignable, garder la demande avec le statut `echec` au lieu de la perdre
- [ ] Tests avec Redis mocké, puis nouvelle version de l'image

**Les deux**

- [ ] Jouer le scénario de Dina via la gateway avec curl ou Postman et vérifier que le récapitulatif apparaît dans les logs de Notifications
- [ ] Écrire `scenario.sh` (ou une collection Postman), qui rejoue le scénario ; il resservira pour toutes les captures suivantes
- [ ] Arrêter Notifications (`kubectl scale deploy/notifications --replicas=0`), envoyer une demande, voir l'événement attendre dans Redis, puis relancer Notifications

**Terminé quand :** un seul `POST /api/visites` via la gateway crée la demande, et le récapitulatif vendeur apparaît dans `GET /api/notifications`, même si Notifications était arrêté au moment de la demande.

**Captures :** les commandes `redis-cli`, tous les pods en Running, les réponses du scénario, la ligne de log de Notifications, un événement en attente dans Redis puis traité.

## 16/20 — Ajouter une base de données

Objectif : les données survivent au redémarrage d'un pod. Comme le suggère le PDF, faire d'abord marcher le code avec une base « in memory » hors Kubernetes, puis passer à PostgreSQL dans le cluster. Références : [PostgreSQL sur K8s](https://github.com/charroux/noops/tree/main/postgres), [MySQL sur K8s](https://github.com/charroux/noops/tree/main/mysql), [kubernetes-volumes](https://github.com/charroux/kubernetes-volumes).

Choix de conception : une seule instance PostgreSQL avec une base par service (`biens_db`, `visites_db`, `notifications_db`). Un service ne lit jamais les tables d'un autre ; ils ne communiquent que par les API et les événements.

**Personne B — Persistance dans le code**

- [ ] Utiliser l'ORM Django dans les trois services, avec la chaîne de connexion lue dans `DATABASE_URL`
- [ ] Étape 1, sans Kubernetes : tout faire tourner avec SQLite (`sqlite:///:memory:` dans les tests, un fichier en local) et faire passer les tests
- [ ] Étape 2 : passer `DATABASE_URL` sur PostgreSQL, créer les tables au démarrage avec les migrations Django, pré-remplir Biens avec les biens d'exemple
- [ ] Rebuilder et pousser les images en version `2.0`

**Personne A — PostgreSQL dans le cluster**

- [ ] Déployer PostgreSQL : un StatefulSet (ou Deployment) + Service + PersistentVolumeClaim, en suivant l'exemple noops/postgres
- [ ] Mettre le mot de passe de la base dans un `Secret` Kubernetes et les paramètres non sensibles dans une `ConfigMap` ; les injecter dans les trois Deployments
- [ ] Ajouter un script d'initialisation (ConfigMap montée dans `/docker-entrypoint-initdb.d`) qui crée les trois bases
- [ ] Tester la persistance : créer un bien, faire `kubectl delete pod` sur Biens et sur Postgres, vérifier que le bien est toujours là

**Terminé quand :** après suppression de tous les pods, l'API renvoie toujours les biens, les demandes de visite et l'historique des notifications.

**Captures :** `kubectl get pvc,pods`, une requête `psql` montrant des lignes dans chaque base, la réponse de l'API après suppression des pods.

## 18/20 — Sécuriser le cluster

Objectif : couvrir chaque point de la liste sécurité du PDF, avec une preuve à montrer pour chacun. Références : [RBAC Kubernetes](https://kubernetes.io/fr/docs/reference/access-authn-authz/rbac/), [migration mTLS Istio](https://istio.io/latest/docs/tasks/security/authentication/mtls-migration/), [paramètres de sécurité Docker Hub](https://hub.docker.com/settings/security).

**Personne A — Sécurité du mesh et du transport**

- [ ] Activer le mTLS strict sur le namespace avec une `PeerAuthentication` Istio (`mode: STRICT`), en suivant le guide de migration (PERMISSIVE d'abord, puis STRICT)
- [ ] Prouver que ça marche : un pod sans sidecar ne peut plus appeler Biens ; Kiali affiche le cadenas sur chaque lien
- [ ] Ajouter des règles `AuthorizationPolicy` : seuls Visites et Notifications peuvent accéder à Redis ; seule la gateway peut appeler Notifications ; seuls la gateway et Visites peuvent appeler Biens
- [ ] HTTPS sur la gateway : créer un certificat auto-signé (`openssl`), le stocker dans un Secret TLS, mettre `tls.mode: SIMPLE` sur la Gateway Istio, tester avec `curl -k https://...`

**Personne B — Contrôle d'accès et chaîne d'approvisionnement**

- [ ] RBAC : créer un ServiceAccount par service sans droits supplémentaires, plus un `Role` + `RoleBinding` en lecture seule (par exemple un utilisateur « viewer » qui ne peut que `get`/`list` les pods) ; le prouver avec `kubectl auth can-i`
- [ ] Lancer les conteneurs en non-root (`USER` dans les Dockerfiles, `securityContext.runAsNonRoot: true`, `readOnlyRootFilesystem` quand c'est possible) et fixer des limites CPU/mémoire
- [ ] Docker Hub : activer la 2FA, pousser avec un personal access token au lieu du mot de passe, passer les dépôts en privé si possible
- [ ] Scanner les images avec Trivy (ou Docker Scout) et corriger les failles critiques, par exemple en mettant à jour l'image de base
- [ ] Lancer un outil de contrôle de sécurité Kubernetes (kube-bench ou Kubescape) et noter dans le rapport ce qu'il a signalé et ce que vous avez corrigé

**Terminé quand :** le scénario passe toujours en HTTPS avec le mTLS STRICT activé, et chaque mesure de sécurité a une capture qui la prouve.

**Captures :** PeerAuthentication appliquée, un appel refusé depuis un pod sans sidecar, les résultats de `kubectl auth can-i`, Trivy avant/après, le rapport de l'outil de scan, la page 2FA de Docker Hub.

## 20/20 — Déploiement cloud et bonus

Objectif : faire tourner les mêmes manifestes sur un cluster cloud, et ajouter les extras qui comptent pour « l'intégration » et la « présentation ». Choisissez le cloud tôt : Google Cloud (GKE) est le plus adapté, car les Google labs que vous faites déjà l'utilisent et les nouveaux comptes ont des crédits gratuits. Supprimez le cluster dès que les captures sont prises, pour ne pas épuiser vos crédits.

**Personne A — Cloud**

- [ ] Créer un petit cluster GKE (2 nœuds, ou Autopilot), connecter `kubectl`, y installer Istio
- [ ] Réutiliser les manifestes `k8s/` ; pour la base, soit garder Postgres dans le cluster avec un PersistentVolume cloud, soit utiliser Cloud SQL
- [ ] Exposer la gateway sur une IP publique et jouer le scénario dessus
- [ ] Optionnel : un workflow GitHub Actions qui lance les tests et pousse les images à chaque merge sur `main`

**Personne B — Email réel + front end**

- [ ] Canal email réel dans Notifications : SMTP avec `django.core.mail` (mot de passe d'application Gmail, ou Mailtrap pour les tests), identifiants dans un Secret Kubernetes, bascule `NOTIFICATION_MODE=simule|email`
- [ ] Envoyer un vrai récapitulatif à une adresse vendeur de test et faire une capture de l'email reçu
- [ ] Front end optionnel (React ou HTML/JS simple, servi par son propre conteneur derrière la gateway) : liste des biens avec filtres, page détail, formulaire de demande de visite, message de confirmation

**Bonus — gRPC (si le temps le permet, celui qui est en avance)**

- [ ] Remplacer la vérification Visites → Biens par un appel gRPC : un `biens.proto` avec `GetBien(id)`, un serveur gRPC dans Biens à côté du REST, un client dans Visites (`grpcio`, `grpcio-tools`). Référence : [charroux/gRPCSpring](https://github.com/charroux/gRPCSpring) (en Java, mais le principe est le même)

**Terminé quand :** le scénario tourne sur le cluster cloud via une URL publique, et un vrai email arrive dans la boîte du vendeur.

## Planning et livrables

Il reste six semaines. Les dates laissent une marge avant Noël, et vous pouvez les décaler selon vos semaines d'alternance.

| Date cible | Palier | Responsable principal |
| --- | --- | --- |
| Nov 18, 2026 | Étape 0 — mise en place, contrats figés | Les deux |
| Nov 23, 2026 | 10/20 — Biens sur Minikube | A (code), B (K8s) |
| Nov 30, 2026 | 12/20 — gateway | A (gateway), B (code Visites) |
| Dec 7, 2026 | 14/20 — Visites relié à Biens en REST | A (routage), B (Visites) |
| À fixer | 15/20 — événements Redis, scénario complet | A (Redis, Notifications), B (publication dans Visites) |
| Dec 14, 2026 | 16/20 — PostgreSQL + persistance | B (code), A (cluster) |
| Dec 20, 2026 | 18/20 — sécurité | A (mTLS, HTTPS), B (RBAC, images) |
| Dec 24, 2026 | 20/20 — cloud, email réel, brouillon du rapport | A (cloud), B (email, front) |
| Jan 3, 2027 | Email de rendu envoyé | Les deux |

### Ce qu'il faut envoyer (Master MLSD)

- [ ] Un email à benoit.charroux@gmail.com avant la date limite
- [ ] Le lien du dépôt GitHub (un par binôme), avec un README qui explique comment lancer le projet
- [ ] Un mini rapport avec des captures d'écran de ce que le prof doit s'attendre à voir, palier par palier
- [ ] Les captures individuelles des Google labs de chacun (depuis la page d'activité de votre profil) : celles de A et celles de B séparément

### Plan du rapport

1. Le projet et le scénario (Dina), avec le schéma d'architecture
2. Une section par palier atteint : ce qui a été fait, le YAML ou la commande clé, les captures
3. Les mesures de sécurité et ce que les outils de scan ont trouvé
4. Qui a fait quoi (Personne A / Personne B)
5. Limites et pistes d'amélioration

Conseil : prenez les captures listées dans chaque palier dès qu'il est validé, pas à la fin. Un changement ultérieur peut casser un état précédent, et le reconstruire prend des heures.
