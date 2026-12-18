#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
main.py
-------

Punctul de intrare al aplicației CLI pentru organizarea fișierelor.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import utils
import history
import organizer
import config  # necesar pentru ca organizer să poată accesa config.DEFAULT_TARGET_DIR


def main() -> None:
    """
    Creează parserul de argumente, validează calea țintă și apelează
    funcțiile corespunzătoare din organizer sau history.
    """
    # Asigurăm că organizer poate accesa config
    organizer.config = config

    parser = argparse.ArgumentParser(
        description="Organizează fișierele dintr-un director."
    )
    parser.add_argument(
        "target",
        nargs="?",
        default=os.path.expanduser("~/Downloads"),
        help="Directorul țintă (implicit ~/Downloads)",
    )
    parser.add_argument(
        "--aplica",
        action="store_true",
        help="Mută efectiv fișierele în loc să afișeze preview",
    )
    parser.add_argument(
        "--anuleaza",
        action="store_true",
        help="Restaurează ultimele mutări din istoric",
    )
    parser.add_argument(
        "--doar-categorie",
        dest="category_filter",
        help="Procesează doar fișierele din această categorie",
    )
    parser.add_argument(
        "--exclude",
        nargs="*",
        default=[],
        help="Exclud extensii (ex.: .txt .jpg)",
    )
    parser.add_argument(
        "--min-size-mb",
        type=float,
        default=None,
        help="Dimensiune minimă a fișierului în MB",
    )
    parser.add_argument(
        "--max-size-mb",
        type=float,
        default=None,
        help="Dimensiune maximă a fișierului în MB",
    )

    args = parser.parse_args()

    # Validăm directorul țintă
    try:
        target_dir: Path = utils.validate_directory(args.target)
    except ValueError as ve:
        print(f"Eroare: {ve}", file=sys.stderr)
        sys.exit(1)

    # Dacă se cere anularea mutărilor
    if args.anuleaza:
        restored_count, restored_paths = history.undo_moves(target_dir)
        print(f"Restaurate {restored_count} fișiere:")
        for p in restored_paths:
            print(f"  - {p}")
        return

    # Pregătim opțiunile pentru organizer
    options = {
        "category_filter": args.category_filter,
        "exclude_exts": args.exclude,
        "min_bytes": (
            int(args.min_size_mb * 1024 * 1024) if args.min_size_mb is not None else None
        ),
        "max_bytes": (
            int(args.max_size_mb * 1024 * 1024) if args.max_size_mb is not None else None
        ),
    }

    # Executăm organizarea
    try:
        organizer.run_organizer(target_dir, apply=args.aplica, options=options)
    except PermissionError as pe:
        print(f"Eroare de permisiune: {pe}", file=sys.stderr)
        print(
            "Sugestie: verificați drepturile de acces la directorul țintă.",
            file=sys.stderr,
        )
        sys.exit(1)
    except FileNotFoundError as fnfe:
        print(f"Eroare: fișier/ director nu există: {fnfe}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Eroare tehnică: {e}", file=sys.stderr)
        print(
            "Sugestie: verificați că aveți permisiuni și că directorul există.",
            file=sys.stderr,
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
