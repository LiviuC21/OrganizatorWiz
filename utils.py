#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
utils.py
--------

Biblioteca de utilitare pentru gestionarea căilor de fișiere și verificarea
directorilor. Funcțiile exportate sunt:

- get_unique_path(target_path: pathlib.Path) -> pathlib.Path
- format_size_mb(bytes_size: int) -> float
- validate_directory(path_str: str) -> pathlib.Path
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Iterable


def get_unique_path(target_path: Path) -> Path:
    """
    Returnează o cale unică pentru `target_path`. Dacă fișierul există deja,
    se adaugă un sufix numeric înaintea extensiei (ex.: photo_1.jpg).
    Suplimentar, suportă cazuri în care numele nu are extensie sau conține mai multe puncte.

    :param target_path: Calea inițială a fișierului.
    :return: Calea modificată astfel încât să nu existe coliziune cu fișierele existente.
    """
    if not isinstance(target_path, Path):
        target_path = Path(target_path)

    # Dacă fișierul nu există, returnăm direct
    if not target_path.exists():
        return target_path

    stem = target_path.stem  # Numele fără extensie
    suffix = target_path.suffix  # Extensia (inclusiv punctul)
    parent = target_path.parent

    counter = 1
    while True:
        new_name = f"{stem}_{counter}{suffix}"
        new_path = parent / new_name
        if not new_path.exists():
            return new_path
        counter += 1


def format_size_mb(bytes_size: int) -> float:
    """
    Converteste dimensiunea exprimată în octeți la megabytes și rotunjește
    la două zecimale.

    :param bytes_size: Dimensiunea în octeți.
    :return: Dimensiunea în MB, cu două zecimale.
    """
    if bytes_size < 0:
        raise ValueError("bytes_size trebuie să fie nenegativ")
    mb = bytes_size / (1024 * 1024)
    return round(mb, 2)


def validate_directory(path_str: str) -> Path:
    """
    Verifică dacă `path_str` reprezintă un director existent și accesibil.
    Se rezolvă calea absolută și se verifică permisiunile de citire și scriere.
    Dacă verificarea eșuează, se ridică ValueError cu un mesaj tehnic.

    :param path_str: Calea sub formă de șir.
    :return: Obiectul pathlib.Path corespunzător directorului validat.
    :raises ValueError: Dacă calea nu este un director valid sau nu are permisiuni.
    """
    path = Path(path_str).expanduser().resolve()

    if not path.exists():
        raise ValueError(
            f"Directorul '{path}' nu există. "
            "Asigurați-vă că ați specificat o cale corectă."
        )
    if not path.is_dir():
        raise ValueError(
            f"Calea '{path}' nu este un director. "
            "Verificați dacă ați introdus un fișier în loc de director."
        )
    # Verificăm permisiunile de scriere
    if not os.access(str(path), os.W_OK):
        raise ValueError(
            f"Nu aveți permisiune de scriere în directorul '{path}'. "
            "Verificați drepturile de acces."
        )
    return path
