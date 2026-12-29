#!/usr/bin/env bash
# Replays Dina's scenario end to end, through the gateway.
# Usage: ./scenario.sh   (needs "minikube tunnel", or GATEWAY_URL=https://localhost:8443)
set -euo pipefail

URL="${GATEWAY_URL:-https://localhost}"
DATE="$(($(date +%Y) + 1))-06-15T14:00:00+02:00"   # always in the future

# -k: the certificate is self-signed.
# call METHOD PATH [JSON] : sets $STATUS (HTTP code) and $BODY
call() {
  local args=(-s -k -m 10 -w '\n%{http_code}' -X "$1")
  [ $# -ge 3 ] && args+=(-H 'Content-Type: application/json' -d "$3")
  local answer
  answer="$(curl "${args[@]}" "$URL$2")" || { echo "Gateway unreachable: $URL"; exit 1; }
  STATUS="${answer##*$'\n'}"
  BODY="${answer%$'\n'*}"
}

expect() {
  if [ "$STATUS" != "$1" ]; then echo "  FAILED: HTTP $STATUS instead of $1: $BODY"; exit 1; fi
  echo "  OK: HTTP $STATUS"
}

first_id() { grep -o '"id": *[0-9]*' <<<"$BODY" | head -1 | grep -o '[0-9]*$'; }

visite() {
  echo "{\"bien_id\": $1, \"nom\": \"Dina Benali\", \"telephone\": \"0612345678\", \"email\": \"dina@example.com\", \"date_souhaitee\": \"$2\", \"message\": \"Plutot l'apres-midi\"}"
}

echo "1. Dina lists the available rentals in Lyon"
call GET "/api/biens?transaction=location&ville=Lyon&statut=disponible"; expect 200
BIEN="$(first_id)" || { echo "  FAILED: no property found"; exit 1; }

echo "2. She opens property $BIEN"
call GET "/api/biens/$BIEN"; expect 200
echo "  $BODY"

echo "3. She asks for a visit"
call POST /api/visites "$(visite "$BIEN" "$DATE")"; expect 201
VISITE="$(first_id)"
grep -q '"statut": *"envoyee"' <<<"$BODY" || { echo "  FAILED: event not published: $BODY"; exit 1; }
echo "  Request $VISITE saved, event published in Redis"

echo "4. Notifications reads the event and notifies the seller"
for _ in $(seq 10); do
  call GET /api/notifications
  if grep -q "\"visite_id\": *$VISITE[,}]" <<<"$BODY"; then echo "  OK: notification created"; break; fi
  sleep 1
done
grep -q "\"visite_id\": *$VISITE[,}]" <<<"$BODY" || { echo "  FAILED: no notification for request $VISITE"; exit 1; }

echo "5. Refused requests"
echo "  unknown property";  call POST /api/visites "$(visite 999999 "$DATE")"; expect 404
echo "  date in the past";  call POST /api/visites "$(visite "$BIEN" 2020-01-01T10:00:00+01:00)"; expect 400
call GET "/api/biens?statut=loue"
LOUE="$(first_id)" || { echo "  FAILED: no rented property"; exit 1; }
echo "  rented property";   call POST /api/visites "$(visite "$LOUE" "$DATE")"; expect 409

echo "Scenario complete."
