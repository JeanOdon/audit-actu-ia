#!/usr/bin/env python3
"""Télécharge et extrait le release de traces Mistral Discovery (GitHub, tarball).

Usage :
    python scripts/fetch_release.py --dest data/mistral-discovery-release
"""

from __future__ import annotations

import argparse
import io
import shutil
import sys
import tarfile
import urllib.request
from pathlib import Path

SLUG = "mistral/mistral-5-discovery-release-20261222"
DEFAULT_REF = "5deb2203b0ae76293d0a2efdb189e0c7ff189a8b"  # commit du 2026-12-22
DEFAULT_URL = f"https://codeload.github.com/{SLUG}/tar.gz/{DEFAULT_REF}"


def download(url: str, timeout: int = 120) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "audit-actu-ia/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def extract_tarball(data: bytes, dest: Path) -> int:
    """Extrait le tarball en retirant le dossier racine. Retourne le nombre de fichiers."""
    dest = dest.resolve()
    dest.mkdir(parents=True, exist_ok=True)
    count = 0
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tf:
        for member in tf.getmembers():
            if not member.isfile():
                continue
            parts = Path(member.name).parts
            if len(parts) < 2 or any(p in ("..", "") for p in parts):
                continue
            target = (dest / Path(*parts[1:])).resolve()
            if target != dest and dest not in target.parents:
                raise RuntimeError(f"Chemin dangereux dans l'archive : {member.name}")
            target.parent.mkdir(parents=True, exist_ok=True)
            src = tf.extractfile(member)
            if src is None:
                continue
            target.write_bytes(src.read())
            count += 1
    return count


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Telecharge le release maths_traces de Mistral Discovery.")
    ap.add_argument("--dest", default="data/mistral-discovery-release", help="Dossier de destination.")
    ap.add_argument("--url", default=DEFAULT_URL, help="URL du tarball (par defaut : commit epingle).")
    ap.add_argument("--force", action="store_true", help="Remplace le dossier existant.")
    args = ap.parse_args(argv)

    dest = Path(args.dest)
    if dest.exists() and any(dest.iterdir()):
        if not args.force:
            print(f"Deja present : {dest} (utiliser --force pour retelecharger).")
            return 0
        shutil.rmtree(dest)

    print(f"Telechargement : {args.url}")
    data = download(args.url)
    n = extract_tarball(data, dest)
    print(f"OK : {n} fichiers extraits dans {dest}")
    print(f"Donnees : {dest / 'maths_traces'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
