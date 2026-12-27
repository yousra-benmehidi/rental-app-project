# CLAUDE.md

Context for Claude Code working in this repo. Read this first.

## Project

University project for the Distributed Programming module (Master MLSD, Université Paris Cité), done by a pair (binôme).
A real estate app for **sale and rental** of properties, built as **Python microservices** on **Docker + Kubernetes**.

Grading rewards, in order: full integration of as many technologies as possible (web services, Docker, Kubernetes, gateway, service mesh, DB, security, cloud), then code quality, then features, then front-end presentation.
**Submission deadline: 3 January 2027.** Deliverables: this GitHub repo, a short report with screenshots, and each member's Google labs screenshots.

When in doubt, prefer a working, well-integrated setup over extra features.

## User scenario

Dina looks for a flat:
1. She lists properties and filters by transaction (`vente` / `location`), city, price.
2. She opens a property detail: title, type, city, surface, price, status.
3. She submits a visit request: name, phone, email, preferred date, message.
4. **Visites** asks **Biens** whether the property exists and is `disponible`, then saves the request.
5. **Visites** calls **Notifications**, which builds a summary (property, client contact, date, message) and sends it to the seller.
6. Dina gets a confirmation.

## Architecture

```
            ┌──────────────────── Istio ingress gateway ────────────────────┐
            │  /api/biens        /api/visites        /api/notifications    │
            └──────┬──────────────────┬──────────────────────┬─────────────┘
                   ▼                  ▼                      ▼
                 Biens  ◄──────────  Visites  ──────────►  Notifications
                   │                  │                      │
                biens_db          visites_db          notifications_db
                        (one PostgreSQL instance, one database per service)
```

- Three services, each its own Django project, image, Deployment and Service.
- Services talk **only through their REST APIs**. Never read another service's database.
- Internal URLs come from env vars: `BIENS_URL`, `NOTIFICATIONS_URL` (e.g. `http://biens:8000`).
- Optional bonus: Visites → Biens check over **gRPC** (`biens.proto`, `GetBien(id)`).

## Stack

Python 3.12, Django + Django REST Framework (one Django project per service), Gunicorn, drf-spectacular (Swagger), requests/httpx for service-to-service calls, Django ORM + migrations, pytest-django, Docker, Minikube, Istio, PostgreSQL.
Optional: React front end (or Django templates), gRPC, GitHub Actions, GKE for cloud deployment.

## Domain rules (enforce in code and tests)

- A property has exactly one `transaction`: `vente` or `location`. Never both.
- `prix` is a total price for `vente`, a monthly rent for `location`. The API also returns `prix_label` ("250 000 €" / "950 € / mois").
- `statut` ∈ `disponible`, `vendu`, `loue`. `vendu` only allowed if `transaction = vente`; `loue` only if `transaction = location`.
- A visit request is only accepted if the property exists (else 404) and is `disponible` (else 409), and `date_souhaitee` is in the future (else 400).
- If Biens is unreachable, Visites returns 503 (use timeouts on every outgoing call).
- If Notifications fails, the visit request is kept with `statut = echec`, never lost.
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
| visites | `POST /visites` | Create request (checks Biens, calls Notifications) |
| visites | `GET /visites`, `GET /visites/{id}`, `GET /biens/{id}/visites` | Read requests |
| notifications | `POST /notifications` | Build and send / simulate the summary |
| notifications | `GET /notifications` | History |
| all | `GET /health` | Liveness / readiness probe |

The contract in `docs/api.md` is the source of truth. Don't change field names or status codes without updating it and telling the other person.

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

- Settings from environment variables (`DATABASE_URL`, `BIENS_URL`, `NOTIFICATIONS_URL`, `NOTIFICATION_MODE`, `SECRET_KEY`, `DEBUG`). Never hardcode secrets; never commit `.env`.
- Local/dev and tests use SQLite; in-cluster uses PostgreSQL. Switching must only need `DATABASE_URL`.
- Every service exposes `/health` and logs in a structured way (one line per event).
- Dockerfiles: `python:3.12-slim`, non-root `USER`, run with `gunicorn <project>.wsgi:application --bind 0.0.0.0:8000`.
- Images: `<dockerhub-user>/immo-biens`, `immo-visites`, `immo-notifications`, tagged with versions (`1.0`, `2.0`...), never only `latest`.
- Kubernetes: readiness + liveness probes on `/health`, CPU/memory limits, `securityContext.runAsNonRoot: true`, secrets in `Secret`, config in `ConfigMap`.
- Tests: pytest-django; mock outgoing HTTP calls in unit tests. Each business rule above has at least one test.
- One branch per task, pull request reviewed by the other member.

## Milestones (grading ladder from the assignment)

- [x] **10/20** — Biens service: Dockerfile, image on Docker Hub, Kubernetes Deployment + Service on Minikube
- [x] **12/20** — Gateway: Ingress, then Istio Gateway + VirtualService
- [ ] **14/20** — Visites (+ Notifications) deployed and linked; full scenario works through the gateway
- [ ] **16/20** — PostgreSQL in the cluster with a PersistentVolume; data survives pod deletion
- [ ] **18/20** — Security: RBAC, Istio strict mTLS + AuthorizationPolicy, HTTPS on the gateway, Docker Hub 2FA + tokens, image scan (Trivy), cluster scan (kube-bench / Kubescape)
- [ ] **20/20** — Cloud deployment (GKE); bonuses: real email, front end, gRPC, CI

Work milestone by milestone: don't start the next one until the current one is working and screenshotted. Update the checkboxes above as milestones are reached.

## Team split

- **Person A (Youss)**: Biens and Notifications services, Docker Hub, Kubernetes manifests, gateway, Istio, mTLS / HTTPS, cloud.
- **Person B (partner)**: Visites service (including its call to Notifications), database code, RBAC and image security, real email, optional front end.

## Useful commands

```bash
# local dev (inside a service folder)
python manage.py migrate && python manage.py runserver 0.0.0.0:8000
pytest

# docker
docker build -t <user>/immo-biens:1.0 biens-service/
docker push <user>/immo-biens:1.0

# kubernetes
minikube start
kubectl apply -f k8s/base/
kubectl get pods,svc
kubectl logs deploy/notifications
minikube tunnel            # expose the Istio ingress gateway

# end-to-end check
./scenario.sh
```

## Notes for Claude

- Keep each service small and readable; this is a teaching project, clarity beats cleverness.
- When adding a feature, also add or update: the test, the K8s manifest if config changes, `docs/api.md` if the API changes, and the README if the run steps change.
- When finishing a milestone, list the screenshots worth taking for the report.
- Don't introduce new infrastructure (message brokers, other databases, other languages) without being asked.