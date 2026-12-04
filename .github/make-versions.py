#!/usr/bin/env python3
"""Génère versions.txt : la liste des pages HTML du dépôt, lue par index.html.

Format (une ligne par fichier, séparateur « | ») :
    fichier|titre|description|tags|date du dernier commit|taille

Les lignes qui commencent par # sont ignorées par index.html.

Pour chaque page :
  - le titre vient de <title> (ou du nom du fichier s'il est absent) ;
  - la description de <meta name="description"> ;
  - les tags de <meta name="keywords"> (séparés par « ; ») ;
  - une page encodée en base64 (document.write(atob(...))) est décodée
    pour lire ses balises sans la modifier.

PRESENTATION permet de soigner l'affichage d'une page dont les balises
sont absentes ou trop courtes : les pages inconnues restent listées
automatiquement, avec leur <title> ou leur nom de fichier.

Aucune dépendance : le script tourne dans GitHub Actions, qui commite
versions.txt ; Vercel redéploie ensuite le site statique tout seul.
"""
from __future__ import annotations

import base64
import re
import subprocess
import sys
import unicodedata
from datetime import datetime
from html import unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "versions.txt"


def norm(name: str) -> str:
    """Clé de comparaison d'un nom de fichier (accents et casse neutralisés)."""
    return unicodedata.normalize("NFC", name).casefold()


EXCLUDED = {norm("index.html")}

# Présentation personnalisée (facultative) : titre, description, tags.
# La clé est le nom exact du fichier (NFC, insensible à la casse).
PRESENTATION = {
    norm("Droits du patient Décembre 2026.html"): (
        "Édition 1 — Les droits du patient",
        "10 situations réelles du domicile, une correction expliquée à chaque étape, "
        "un score par pôle et l'envoi du résultat par mail.",
        ["Jeu", "10 situations", "9 pôles", "Édition 1"],
    ),
}

HEADER = """# APC — index des pages HTML du depot.
# Genere automatiquement par .github/make-versions.py : ne pas editer a la main.
# Format : fichier|titre|description|tags|date|taille
"""


def clean(value: str) -> str:
    """Une seule ligne, sans le séparateur du format."""
    value = re.sub(r"\s+", " ", unescape(value or "")).strip()
    return value.replace("|", "/")


def with_payload(html: str) -> str:
    """Si la page est encodée en base64 (atob), renvoie le HTML décodé."""
    if re.search(r"<title|<meta|<body", html, re.I):
        return html
    found = re.search(r"atob\(\s*['\"]([A-Za-z0-9+/=\s]+)['\"]\s*\)", html)
    if not found:
        return html
    try:
        return base64.b64decode(found.group(1)).decode("utf-8", errors="replace")
    except (ValueError, TypeError):
        return html


def meta(html: str, name: str) -> str:
    """Contenu d'une balise <meta name="...">, quel que soit l'ordre des attributs."""
    patterns = (
        r'<meta[^>]*\bname=["\']{n}["\'][^>]*\bcontent=["\']([^"\']*)["\']',
        r'<meta[^>]*\bcontent=["\']([^"\']*)["\'][^>]*\bname=["\']{n}["\']',
    )
    for pattern in patterns:
        found = re.search(pattern.format(n=re.escape(name)), html, re.I)
        if found:
            return clean(found.group(1))
    return ""


def page_title(html: str, fallback: str) -> str:
    found = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    return clean(found.group(1)) if found else fallback


def last_commit(path: Path, fallback: str) -> str:
    """Date (AAAA-MM-JJ) du dernier commit qui a touché le fichier."""
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cs", "--", path.name],
            cwd=ROOT, capture_output=True, text=True, timeout=20,
        )
        if out.returncode == 0 and out.stdout.strip():
            return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        pass
    return fallback


def human_size(size: int) -> str:
    if size >= 1024 * 1024:
        return f"{size / (1024 * 1024):.1f} Mo".replace(".", ",")
    return f"{max(1, round(size / 1024))} Ko"


def main() -> int:
    today = datetime.now().strftime("%Y-%m-%d")
    lines = [HEADER]

    for path in sorted(ROOT.glob("*.html")):
        if norm(path.name) in EXCLUDED or not path.is_file():
            continue

        html = with_payload(path.read_text(encoding="utf-8", errors="replace"))
        override = PRESENTATION.get(norm(path.name))

        if override:
            title, description, tags = override
            tags = list(tags)
        else:
            title = page_title(html, path.stem)
            description = meta(html, "description") or "Page HTML du projet APC."
            tags = [clean(t) for t in meta(html, "keywords").split(";") if clean(t)]

        lines.append(
            "|".join([
                path.name,
                clean(title),
                clean(description),
                ";".join(clean(t) for t in tags),
                last_commit(path, today),
                human_size(path.stat().st_size),
            ])
        )

    content = "\n".join(lines) + "\n"
    if OUT.exists() and OUT.read_text(encoding="utf-8") == content:
        print("versions.txt deja a jour.")
        return 0

    OUT.write_text(content, encoding="utf-8", newline="\n")
    print(f"versions.txt ecrit ({len(lines) - 1} page(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
