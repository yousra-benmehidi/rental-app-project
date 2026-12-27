# CLAUDE.md

Context for Claude Code working in this repo. Read this first.

## Project

University project for the Distributed Programming module (Master MLSD, Université Paris Cité), done by a pair (binôme).
A real estate app for **sale and rental** of properties, built as **Python microservices** on **Docker + Kubernetes**.

Grading rewards, in order: full integration of as many technologies as possible (web services, Docker, Kubernetes, gateway, service mesh, events with Redis, DB, security, cloud), then code quality, then features, then front-end presentation.
**Submission deadline: 3 January 2027.** Deliverables: this GitHub repo, a short report with screenshots, and each member's Google labs screenshots.

When in doubt, prefer a working, well-integrated setup over extra features.

## User scenario

Dina looks for a flat:
1. She lists properties and filters by transaction (`vente` / `location`), city, price.
2. She opens a property detail: title, type, city, surface, price, status.
3. She submits a visit request: name, phone, email, preferred date, message.
4. **Visites** asks **Biens** whether the property exists and is `disponible`, then saves the request.
5. **Visites** publishes a `visite_demandee` event in a Redis list. **Notifications** reads it, builds a summary (property, client contact, date, message) and sends it to the seller.
6. Dina gets a confirmation.

## Architecture

```
            ┌──────────────────── Istio ingress gateway ────────────────────┐
            │  /api/biens        /api/visites        /api/notifications    │
            └──────┬──────────────────┬──────────────────────┬─────────────┘
                   ▼                  ▼                      ▼
                 Biens  ◄── REST ───  Visites  ── Redis ─►  Notifications
                   │                  │                      │
                biens_db          visites_db          notifications_db
                        (one PostgreSQL instance, one database per service)
```

- Three services, each its own Django project, image, Deployment and Service.
- Visites → Biens is a **REST** call. Visites → Notifications is an **event** in a Redis list (required by the assignment for 15/20), never a REST call. Never read another service's database.
- Redis Lists only (`RPUSH` / `BLMOVE` / `LREM`), as in the professor's course: no Streams, no pub/sub. The event format and list names are in `docs/api.md`.
- Internal URLs come from env vars: `BIENS_URL` (e.g. `http://biens:8000`), `REDIS_URL` (e.g. `redis://redis:6379/0`).
- Optional bonus: Visites → Biens check over **gRPC** (`biens.proto`, `GetBien(id)`).

## Stack

Python 3.12, Django + Django REST Framework (one Django project per service), Gunicorn, drf-spectacular (Swagger), httpx for REST calls between services, Redis (redis-py) for events, Django ORM + migrations, pytest-django, Docker, Minikube, Istio, PostgreSQL.
Optional: React front end (or Django templates), gRPC, GitHub Actions, GKE for cloud deployment.

## Domain rules (enforce in code and tests)

- A property has exactly one `transaction`: `vente` or `location`. Never both.
- `prix` is a total price for `vente`, a monthly rent for `location`. The API also returns `prix_label` ("250 000 €" / "950 € / mois").
- `statut` ∈ `disponible`, `vendu`, `loue`. `vendu` only allowed if `transaction = vente`; `loue` only if `transaction = location`.
- A visit request is only accepted if the property exists (else 404) and is `disponible` (else 409), and `date_souhaitee` is in the future (else 400).
- If Biens is unreachable, Visites returns 503 (use timeouts on every outgoing call).
- After saving, Visites publishes the event: `statut = envoyee` if it is in Redis, `echec` if Redis is unreachable. The request is kept and returned with 201 either way.
- If Notifications is down, events wait in Redis and are handled when it comes back. An event received twice creates only one notification.
- Notifications run in **simulated mode** first (logged + saved), real email (SMTP) later via `NOTIFICATION_MODE=simule|email`. WhatsApp is out of scope.

Field and value names are in French on purpose (`bien`, `vente`, `loue`, `date_souhaitee`...). Keep them; code comments, commits and docs can be in English.

## Data model

| Entity | Service | Fields |
| --- | --- | --- |
| Bien | biens | id, titre, type (appartement, maison, studio, terrain), transaction, ville, surface (m²), prix (€), statut, description, vendeur_nom, vendeur_email, created_at |
| DemandeVisite | visites | id, bien_id, nom, telephone, email, date_souhaitee, message, statut (en_attente / envoyee / echec), created_at |
| Notification | notifications | id, visite_id, destinataire, sujet, contenu, canal (simule / email), statut (envoyee / echec), sent_at |

`DemandeVisite.bien_id` is a plain integer, not a foreign key (the property lives in another service).

## API

| Service | Endpoint | Purpose |
| --- | --- | --- |
| biens | `GET /biens?transaction=&ville=&statut=&prix_max=` | List / filter |
| biens | `GET /biens/{id}` | Detail |
| biens | `POST /biens`, `PUT /biens/{id}`, `DELETE /biens/{id}` | Manage |
| biens | `PATCH /biens/{id}/statut` | Change status (rule checked) |
| visites | `POST /visites` | Create request (checks Biens, publishes `visite_demandee`) |
| visites | `GET /visites`, `GET /visites/{id}`, `GET /biens/{id}/visites` | Read requests |
| notifications | `GET /notifications` | History (created from events, no POST) |
| all | `GET /health` | Liveness / readiness probe |

The contract in `docs/api.md` is the source of truth. Don't change field names, status codes or the event format without updating it and telling the other person.

## Repo layout

```
immo-microservices/
  biens-service/            Django project + app, tests/, Dockerfile, requirements.txt
  visites-service/
  notifications-service/
  frontend/                 optional
  k8s/
    base/                   Deployments, Services, ConfigMaps
    gateway/                Ingress (quick option)
    istio/                  Gateway, VirtualServices, DestinationRules, PeerAuthentication, AuthorizationPolicy
    redis/                  Redis Deployment + Service (events)
    db/                     PostgreSQL StatefulSet, PVC, init script
    security/               RBAC, ServiceAccounts
  docs/
    api.md
    report/
    screenshots/            one folder per milestone
  scenario.sh               replays Dina's scenario end to end
  README.md
```

## Conventions

- Settings from environment variables (`DATABASE_URL`, `BIENS_URL`, `REDIS_URL`, `NOTIFICATION_MODE`, `SECRET_KEY`, `DEBUG`). Never hardcode secrets; never commit `.env`.
- Local/dev and tests use SQLite; in-cluster uses PostgreSQL. Switching must only need `DATABASE_URL`.
- Every service exposes `/health` and logs in a structured way (one line per event).
- Dockerfiles: `python:3.12-slim`, non-root `USER`, run with `gunicorn <project>.wsgi:application --bind 0.0.0.0:8000`.
- Images: `<dockerhub-user>/immo-biens`, `immo-visites`, `immo-notifications`, tagged with versions (`1.0`, `2.0`...), never only `latest`.
- Kubernetes: readiness + liveness probes on `/health`, CPU/memory limits, `securityContext.runAsNonRoot: true`, secrets in `Secret`, config in `ConfigMap`.
- Tests: pytest-django; mock outgoing HTTP calls and Redis in unit tests. Each business rule above has at least one test.
- One branch per task, pull request reviewed by the other member.

## Milestones (grading ladder from the assignment)

- [x] **10/20** — Biens service: Dockerfile, image on Docker Hub, Kubernetes Deployment + Service on Minikube
- [x] **12/20** — Gateway: Ingress, then Istio Gateway + VirtualService
- [ ] **14/20** — Visites deployed and linked to Biens over REST, inside the service mesh, reachable through the gateway
- [ ] **15/20** — Notifications linked to Visites through a list of events in Redis; Dina's full scenario works through the gateway
- [ ] **16/20** — PostgreSQL in the cluster with a PersistentVolume; data survives pod deletion
- [ ] **18/20** — Security: RBAC, Istio strict mTLS + AuthorizationPolicy, HTTPS on the gateway, Docker Hub 2FA + tokens, image scan (Trivy), cluster scan (kube-bench / Kubescape)
- [ ] **20/20** — Cloud deployment (GKE); bonuses: real email, front end, gRPC, CI

Work milestone by milestone: don't start the next one until the current one is working and screenshotted. Update the checkboxes above as milestones are reached.

## Team split

- **Person A (Youss)**: Biens and Notifications services (including reading the events), Redis, Docker Hub, Kubernetes manifests, gateway, Istio, mTLS / HTTPS, cloud.
- **Person B (partner)**: Visites service (including publishing the `visite_demandee` event), database code, RBAC and image security, real email, optional front end.

## Useful commands

```bash
# local dev (inside a service folder)
python manage.py migrate && python manage.py runserver 0.0.0.0:8000
pytest

# docker
docker build -t <user>/immo-biens:1.0 biens-service/
docker push <user>/immo-biens:1.0

# redis (local dev)
docker run -d --name redis -p 6379:6379 redis:7-alpine
docker exec redis redis-cli LRANGE visites:evenements 0 -1   # waiting events

# kubernetes
minikube start
kubectl apply -f k8s/redis/ -f k8s/base/
kubectl get pods,svc
kubectl logs deploy/notifications -c consumer   # the event reader (-c api for the API)
minikube tunnel            # expose the Istio ingress gateway

# end-to-end check
./scenario.sh
```

## Notes for Claude

- Keep each service small and readable; this is a teaching project, clarity beats cleverness.
- When adding a feature, also add or update: the test, the K8s manifest if config changes, `docs/api.md` if the API changes, and the README if the run steps change.
- When finishing a milestone, list the screenshots worth taking for the report.
- Don't introduce new infrastructure (other message brokers, other databases, other languages) without being asked. Redis is the only broker, and only for events.