#!/usr/bin/env python3
"""Prüft, ob die Pflichtdateien des Seidenbit-Standards im Repo liegen.

Aufruf: python3 pflichtdateien.py README.md LICENSE ...
Eine Datei zählt nur, wenn sie existiert und nicht leer ist.
"""
import os
import sys


def main(dateien: list[str]) -> int:
    fehlend = [d for d in dateien if not (os.path.isfile(d) and os.path.getsize(d) > 0)]
    for d in dateien:
        print(("fehlt   " if d in fehlend else "ok      ") + d)
    if fehlend:
        for d in fehlend:
            print(f"::error file={d}::Pflichtdatei fehlt oder ist leer: {d}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
