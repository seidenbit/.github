# seidenbit/.github

Gemeinsame Einstellungen der Organisation Seidenbit.

| Pfad | Zweck |
|---|---|
| `profile/README.md` | Profilseite der Organisation |
| `.github/workflows/profilseite.yml` | aktualisiert die Projekttabelle der Profilseite |
| `.github/workflows/pruefung.yml` | gemeinsame Pflichtprüfung für Produkt-Repos (Gitleaks, Pflichtdateien, Lizenzen, Schwachstellen) |
| `tools/pflichtdateien.py`, `tools/lizenzpruefung.py` | Skripte der Pflichtprüfung |
| `tools/spiegel.sh` | nächtlicher Spiegel aller Repos auf den Heimserver (Backup) |
| `vorlagen/` | Vorlagen für SECURITY.md, COMPLIANCE.md, Dependabot und den Aufruf der Pflichtprüfung |

## Pflichtprüfung einbinden

`vorlagen/seidenbit-pruefung.yml` nach `.github/workflows/seidenbit-pruefung.yml` im Produkt-Repo kopieren.
Die Prüfung läuft dann bei jedem Pull Request, bei jedem Push auf `main` und einmal pro Woche.

Sie bricht ab, wenn

- Gitleaks im Verlauf ein Geheimnis findet,
- eine Pflichtdatei fehlt (README.md, LICENSE, THIRD_PARTY_NOTICES.md, SECURITY.md, CHANGELOG.md, COMPLIANCE.md),
- eine ausgelieferte npm-Abhängigkeit eine nicht erlaubte Lizenz hat (AGPL, GPL, SSPL, BUSL, NC),
- `npm audit`, `pnpm audit` oder `govulncheck` eine Schwachstelle ab Stufe „high“ meldet.

Tests und Linter bleiben im eigenen CI des Repos.
