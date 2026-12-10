#!/bin/sh
# Spiegelt alle Repos der Organisation seidenbit in ein Backup-Verzeichnis (git clone --mirror).
# Gedacht für einen nächtlichen Lauf auf dem Heimserver, z. B. über das Unraid-Plugin
# „User Scripts“ in einem Wegwerf-Container:
#
#   docker run --rm --entrypoint sh \
#     -v /mnt/user/backup/seidenbit:/spiegel \
#     -v /boot/config/seidenbit-spiegel.token:/token:ro \
#     -v /pfad/zu/spiegel.sh:/spiegel.sh:ro \
#     alpine/git:<feste Version> /spiegel.sh
#
# Braucht nur git und wget oder curl. Das Token ist ein fein granulares GitHub-Token nur mit
# Leserechten (Contents: read, Metadata: read) für die Organisation seidenbit. Es liegt in
# einer Datei, nie im Skript und nie im Repo.
# Die Offsite-Kopie (verschlüsselt) übernimmt ein eigener Schritt danach.
set -eu

ORG="${ORG:-seidenbit}"
ZIEL="${ZIEL:-/spiegel}"
TOKEN_DATEI="${TOKEN_DATEI:-/token}"

[ -r "$TOKEN_DATEI" ] || { echo "Token-Datei $TOKEN_DATEI fehlt" >&2; exit 1; }
TOKEN="$(tr -d ' \r\n' < "$TOKEN_DATEI")"
mkdir -p "$ZIEL"

hole() {
  if command -v curl >/dev/null 2>&1; then
    curl -sSf -H "Authorization: Bearer $TOKEN" -H "Accept: application/vnd.github+json" "$1"
  else
    wget -qO- --header="Authorization: Bearer $TOKEN" --header="Accept: application/vnd.github+json" "$1"
  fi
}

seite=1
repos=""
while :; do
  antwort="$(hole "https://api.github.com/orgs/$ORG/repos?type=all&per_page=100&page=$seite")"
  namen="$(printf '%s' "$antwort" | grep -o '"full_name": *"[^"]*"' | sed 's/.*"\([^"]*\)"$/\1/')"
  [ -n "$namen" ] || break
  repos="$repos $namen"
  seite=$((seite + 1))
done

[ -n "$repos" ] || { echo "Keine Repos gefunden (Token oder Netz prüfen)" >&2; exit 1; }

fehler=0
for voll in $repos; do
  name="${voll#*/}"
  ziel="$ZIEL/$name.git"
  url="https://x-access-token:$TOKEN@github.com/$voll.git"
  if [ -d "$ziel" ]; then
    git -C "$ziel" remote set-url origin "$url"
    git -C "$ziel" remote update --prune >/dev/null 2>&1 || { echo "Fehler bei $voll" >&2; fehler=1; }
  else
    git clone --mirror --quiet "$url" "$ziel" || { echo "Fehler bei $voll" >&2; fehler=1; continue; }
  fi
  # Token nicht in der Konfiguration liegen lassen.
  git -C "$ziel" remote set-url origin "https://github.com/$voll.git"
  echo "ok $voll"
done

date -u +%Y-%m-%dT%H:%M:%SZ > "$ZIEL/LETZTER_LAUF"
exit "$fehler"
