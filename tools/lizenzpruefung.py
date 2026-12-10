#!/usr/bin/env python3
"""Prüft die Lizenzen der Abhängigkeiten gegen die Erlaubt-Liste des Seidenbit-Standards.

Ausgewertet wird package-lock.json (npm, Lockfile-Version 2 oder 3), weil es die Lizenz
jedes Pakets enthält. Für andere Ökosysteme (pnpm, Flutter, Go, Python) listet das Skript
nur einen Hinweis; deren Lizenzen stehen in THIRD_PARTY_NOTICES.md und werden beim Release
von Hand geprüft.

Ergebnis:
  verboten  -> Fehler, CI bricht ab
  hinweis   -> Warnung, muss in COMPLIANCE.md begründet sein
  unbekannt -> Warnung, Lizenz von Hand klären
"""
import json
import os
import re
import sys

ERLAUBT = {
    "MIT", "MIT-0", "ISC", "0BSD", "BSD-2-Clause", "BSD-3-Clause", "Apache-2.0",
    "Unlicense", "Zlib", "OFL-1.1", "CC0-1.0", "BlueOak-1.0.0", "Python-2.0",
}
HINWEIS = {
    "CC-BY-3.0", "CC-BY-4.0", "MPL-2.0", "LGPL-2.1", "LGPL-2.1-only", "LGPL-2.1-or-later",
    "LGPL-3.0", "LGPL-3.0-only", "LGPL-3.0-or-later",
}
VERBOTEN_MUSTER = re.compile(r"\b(AGPL|SSPL|BUSL|GPL-[23]|CC-BY-NC|Commons-Clause)", re.I)
UEBERSPRINGEN = {"node_modules", ".git", ".seidenbit", "build", "dist"}


def einzelne(ausdruck: str) -> list[str]:
    """Zerlegt SPDX-Ausdrücke wie '(MIT OR Apache-2.0)' in Einzellizenzen."""
    teile = re.split(r"\s+(?:OR|AND|WITH)\s+", ausdruck.strip("() "))
    return [t.strip("() ") for t in teile if t.strip("() ")]


def bewerte(ausdruck: str) -> str:
    if not ausdruck:
        return "unbekannt"
    teile = einzelne(ausdruck)
    if " OR " in ausdruck and any(t in ERLAUBT for t in teile):
        return "erlaubt"
    if any(VERBOTEN_MUSTER.search(t) and not t.upper().startswith("LGPL") for t in teile):
        return "verboten"
    if all(t in ERLAUBT for t in teile):
        return "erlaubt"
    if all(t in ERLAUBT or t in HINWEIS for t in teile):
        return "hinweis"
    return "unbekannt"


def pruefe_npm(pfad: str) -> tuple[int, int]:
    with open(pfad, encoding="utf-8") as f:
        daten = json.load(f)
    pakete = daten.get("packages", {})
    verboten = hinweise = 0
    for name, info in sorted(pakete.items()):
        # Entwicklungswerkzeuge werden nicht ausgeliefert und zählen nicht.
        if not name or info.get("link") or info.get("dev"):
            continue
        lizenz = info.get("license") or ""
        if isinstance(lizenz, dict):
            lizenz = lizenz.get("type", "")
        stufe = bewerte(str(lizenz))
        anzeige = name.split("node_modules/")[-1]
        if stufe == "verboten":
            verboten += 1
            print(f"::error file={pfad}::Nicht erlaubte Lizenz {lizenz} in {anzeige}")
        elif stufe in ("hinweis", "unbekannt"):
            hinweise += 1
            print(f"::warning file={pfad}::Lizenz {lizenz or 'ohne Angabe'} in {anzeige} ({stufe})")
    print(f"{pfad}: {verboten} verboten, {hinweise} mit Hinweis (ohne Entwicklungswerkzeuge)")
    return verboten, hinweise


def main(wurzel: str) -> int:
    verboten = 0
    andere = []
    for ordner, unterordner, dateien in os.walk(wurzel):
        unterordner[:] = [u for u in unterordner if u not in UEBERSPRINGEN]
        for d in dateien:
            pfad = os.path.join(ordner, d)
            if d == "package-lock.json":
                v, _ = pruefe_npm(pfad)
                verboten += v
            elif d in ("pnpm-lock.yaml", "pubspec.lock", "go.mod", "requirements.txt", "poetry.lock"):
                andere.append(pfad)
    for pfad in andere:
        print(f"::notice file={pfad}::Nicht automatisch geprüft. Lizenzen in THIRD_PARTY_NOTICES.md pflegen.")
    return 1 if verboten else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
