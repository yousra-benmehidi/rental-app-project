# Contrat d'API

Référence unique pour les API des trois services. Les noms de champs et de valeurs sont en français et ne se traduisent pas. Les services se parlent uniquement par leurs API, jamais en lisant la base de données d'un autre. Chaque service répond aussi à `GET /health`, utilisé par Kubernetes pour vérifier qu'il est en vie.

## Service Biens

Un bien a les champs `id`, `titre`, `type` (appartement, maison, studio ou terrain), `transaction` (vente ou location, jamais les deux), `ville`, `surface` (en m²), `prix`, `prix_label`, `statut` (disponible, vendu ou loue), `description`, `vendeur_nom`, `vendeur_email` et `created_at`.

Le `prix` est un prix total pour une vente et un loyer mensuel pour une location. Le statut `vendu` n'est permis que pour une vente, et `loue` que pour une location.

| Route | Rôle |
| --- | --- |
| `GET /biens` | Lister les biens, avec les filtres `transaction`, `ville`, `statut` et `prix_max` |
| `GET /biens/{id}` | Détail d'un bien |
| `POST /biens` | Créer un bien |
| `PUT /biens/{id}` | Modifier un bien |
| `DELETE /biens/{id}` | Supprimer un bien |
| `PATCH /biens/{id}/statut` | Changer le statut d'un bien |

## Service Visites

Une demande de visite a les champs `id`, `bien_id`, `nom`, `telephone`, `email`, `date_souhaitee`, `message`, `statut` (en_attente, envoyee ou echec) et `created_at`.

| Route | Rôle |
| --- | --- |
| `POST /visites` | Créer une demande de visite |
| `GET /visites` | Lister les demandes |
| `GET /visites/{id}` | Détail d'une demande |
| `GET /biens/{id}/visites` | Demandes pour un bien |

Pour créer une demande, Visites demande d'abord à Biens si le bien existe et s'il est disponible, puis enregistre la demande et appelle Notifications. Si Notifications échoue, la demande est gardée avec le statut `echec`.

## Service Notifications

Une notification a les champs `id`, `visite_id`, `destinataire`, `sujet`, `contenu`, `canal` (simule ou email), `statut` (envoyee ou echec) et `sent_at`.

| Route | Rôle |
| --- | --- |
| `POST /notifications` | Préparer et envoyer (ou simuler) le récapitulatif au vendeur |
| `GET /notifications` | Historique des notifications |

## Codes d'erreur

| Code | Cas |
| --- | --- |
| 400 | Données invalides, par exemple une `date_souhaitee` qui n'est pas dans le futur |
| 404 | Bien ou demande introuvable |
| 409 | Le bien n'est pas disponible |
| 503 | Un autre service est injoignable |
