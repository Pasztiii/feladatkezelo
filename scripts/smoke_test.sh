#!/usr/bin/env bash
# Fustteszt a telepitett alkalmazason. Hasznalat: ./smoke_test.sh http://localhost:8080
set -euo pipefail
BASE_URL="${1:-http://localhost:8080}"

echo "1) Várakozás az alkalmazás indítására (max 30 mp)..."
for i in $(seq 1 30); do
  if curl -fsS "$BASE_URL/health" | grep -q '"status":"ok"'; then
    echo "   OK: az alkalmazás elindult."
    break
  fi
  if [ "$i" -eq 30 ]; then echo "HIBA: az alkalmazás nem indult el."; exit 1; fi
  sleep 1
done

echo "2) Verzió:"
curl -fsS "$BASE_URL/api/version"

echo "3) Üzleti funkció: új feladat felvétele"
RESPONSE=$(curl -fsS -X POST "$BASE_URL/api/tasks" \
  -H 'Content-Type: application/json' \
  -d '{"title":"Füstteszt feladat","priority":"magas"}')
echo "$RESPONSE"
echo "$RESPONSE" | grep -q '"title":"Füstteszt feladat"' || { echo "HIBA: a feladat nem jött létre."; exit 1; }

echo "4) Feladat lezárása"
curl -fsS -X POST "$BASE_URL/api/tasks/1/done" | grep -q '"done":true' \
  || { echo "HIBA: a lezárás nem működik."; exit 1; }

echo "5) Statisztika"
curl -fsS "$BASE_URL/api/stats" | grep -q '"completion_percent":100' \
  || { echo "HIBA: hibás statisztika."; exit 1; }

echo "6) Hibakezelés (üres cím -> 400)"
CODE=$(curl -s -o /dev/null -w '%{http_code}' -X POST "$BASE_URL/api/tasks" \
  -H 'Content-Type: application/json' -d '{"title":""}')
[ "$CODE" = "400" ] || { echo "HIBA: 400 helyett $CODE."; exit 1; }

echo "Minden füstteszt sikeres."
