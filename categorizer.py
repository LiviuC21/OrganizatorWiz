#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
categorizer.py

Logica de rutare a fișierelor către subdosare de categorie și extensie,
și filtrarea candidaților în funcție de opțiunile CLI.
"""

from __future__ import annotations

import os
import pathlib
from typing import Optional, Set

import config


def get_destination_path(base_dir: pathlib.Path, file_path: pathlib.Path) -> Optional[pathlib.Path]:
    """
    Calculează calea de destinație pentru un fișier.

    - R1: Fișierele fără extensie nu sunt mutate (returnează None).
    - R2: Fișierele ascunse (începând cu '.') merg în folderul 'Ascunse'.
    - R3: Restul fișierelor sunt grupate în structura
          Category/extension/ (ex. Documente/pdf/file.pdf).

    :param base_dir: Directorul de bază unde se construiește destinația.
    :param file_path: Calea completă a fișierului sursă.
    :return: Calea completă a destinației sau None dacă nu se mută.
    """
    # Fișier ascuns
    if file_path.name.startswith("."):
        return base_dir / "Ascunse" / file_path.name

    # Fișier fără extensie
    if not file_path.suffix:
        return None

    # Determinăm categoria pe baza extensiei
    category = config.get_category_for_extension(file_path.suffix)
    ext_folder = file_path.suffix.lstrip(".")
    dest = (
        base_dir
        / category
        / ext_folder.lower()
        / file_path.name
    )
    return dest


def should_process_file(
    file_path: pathlib.Path,
    category_filter: str | None,
    exclude_exts: Set[str],
    min_bytes: int | None,
    max_bytes: int | None,
) -> bool:
    """
    Decide dacă un fișier trebuie procesat.

    - Se verifică dimensiunea față de min_bytes și max_bytes.
    - Se exclude extensiile din exclude_exts.
    - Dacă category_filter este specificat, se compară cu categoria fișierului.

    :param file_path: Calea fișierului.
    :param category_filter: Numele categoriei filtrate (în română) sau None.
    :param exclude_exts: Set de extensii excluse (cu punct).
    :param min_bytes: Dimensiune minimă în bytes sau None.
    :param max_bytes: Dimensiune maximă în bytes sau None.
    :return: True dacă fișierul trebuie procesat, False în caz contrar.
    """
    try:
        size = os.path.getsize(file_path)
    except OSError:
        return False

    if min_bytes is not None and size < min_bytes:
        return False
    if max_bytes is not None and size > max_bytes:
        return False

    ext = file_path.suffix.lower()
    if ext in exclude_exts:
        return False

    if category_filter:
        category = config.get_category_for_extension(ext)
        if category != category_filter:
            return False

    return True
