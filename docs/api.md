# Contrat d'API

Référence unique pour les API des trois services. Les noms de champs et de valeurs sont en français et ne se traduisent pas. Visites appelle Biens par son API REST, et prévient Notifications par un événement dans une liste Redis. Un service ne lit jamais la base de données d'un autre. Chaque service répond aussi à `GET /health`, utilisé par Kubernetes pour vérifier qu'il est en vie.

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

Une demande ne peut être ni modifiée ni supprimée par l'API : `PUT`, `PATCH` et `DELETE` renvoient `405`.

`date_souhaitee` est acceptée au format `JJ/MM/AAAA hh:mm` (heure de Paris) ou ISO 8601. Dans les réponses, `date_souhaitee` et `created_at` sont au format `JJ/MM/AAAA hh:mm`.

Pour créer une demande, Visites demande d'abord à Biens si le bien existe et s'il est disponible, puis enregistre la demande (`en_attente`) et publie l'événement `visite_demandee` dans Redis. Le statut devient `envoyee` si l'événement est publié, ou `echec` si Redis est injoignable. Dans les deux cas, la demande est gardée et la réponse est `201`.

`envoyee` veut donc dire que la demande est transmise à Notifications. Le résultat de l'envoi au vendeur se trouve dans le `statut` de la notification.

## Service Notifications

Une notification a les champs `id`, `visite_id`, `destinataire`, `sujet`, `contenu`, `canal` (simule ou email), `statut` (envoyee ou echec) et `sent_at`.

| Route | Rôle |
| --- | --- |
| `GET /notifications` | Historique des notifications |

Il n'y a pas de `POST /notifications` : les notifications sont créées à partir des événements ci-dessous.

Exemple de notification :

```json
{
  "id": 1,
  "visite_id": 12,
  "destinataire": "thomas.roux@example.com",
  "sujet": "Demande de visite : Studio proche tramway",
  "contenu": "Bonjour Thomas Roux, ...",
  "canal": "simule",
  "statut": "envoyee",
  "sent_at": "2027-01-04T10:30:00+01:00"
}
```

Si l'envoi échoue (possible seulement avec le canal `email`), la notification est enregistrée avec le statut `echec`. `sent_at` est la date de la tentative d'envoi.

## Événements (Redis)

| Événement | Émetteur | Récepteur | Liste Redis |
| --- | --- | --- | --- |
| `visite_demandee` | Visites | Notifications | `visites:evenements` |

L'événement est un texte JSON. Tous les champs sont obligatoires, sauf `message`, qui peut être vide ou absent :

```json
{
  "type": "visite_demandee",
  "date": "2027-01-04T10:29:58+01:00",
  "donnees": {
    "visite_id": 12,
    "bien": {
      "id": 3,
      "titre": "Studio proche tramway",
      "ville": "Lyon",
      "prix_label": "520 € / mois",
      "vendeur_nom": "Thomas Roux",
      "vendeur_email": "thomas.roux@example.com"
    },
    "client": {
      "nom": "Dina Benali",
      "telephone": "0612345678",
      "email": "dina@example.com"
    },
    "date_souhaitee": "2027-01-10T14:00:00+01:00",
    "message": "Disponible plutôt l'après-midi."
  }
}
```

- `date` est le moment où l'événement est publié. Les dates sont au format ISO 8601 avec le fuseau horaire.
- Les champs en trop sont ignorés : Visites peut mettre dans `bien` la réponse complète de `GET /biens/{id}`.
- Notifications construit lui-même `destinataire` (l'email du vendeur), `sujet` et `contenu`.

Côté émetteur, Visites ajoute l'événement à la fin de la liste avec `RPUSH`, après avoir enregistré la demande.

Côté récepteur, Notifications :

1. déplace l'événement vers `notifications:en_cours` avec `BLMOVE` (`LEFT` vers `RIGHT`), pour ne pas le perdre en cas d'arrêt pendant le traitement ;
2. enregistre la notification, sauf s'il en existe déjà une pour ce `visite_id` (événement reçu deux fois) ;
3. retire l'événement de `notifications:en_cours` avec `LREM`.

Au démarrage, Notifications reprend d'abord les événements restés dans `notifications:en_cours`. Un événement invalide est écrit dans les logs et déplacé dans `notifications:rejets`, sans bloquer les suivants.

## Codes d'erreur

| Code | Cas |
| --- | --- |
| 400 | Données invalides, par exemple une `date_souhaitee` qui n'est pas dans le futur |
| 404 | Bien ou demande introuvable |
| 405 | Méthode non permise, par exemple `DELETE /visites/{id}` |
| 409 | Le bien n'est pas disponible |
| 503 | Biens est injoignable |
