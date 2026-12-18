#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
history.py
-----------

Gestionarea istoricului de execuție și a jurnalului de acțiuni.
"""

from __future__ import annotations

import json
import pathlib
from datetime import datetime
from typing import List, Dict, Tuple

# Importuri din alte module ale proiectului
import config  # pentru numele fișierelor de log și istoric
import utils   # eventuale utilitare suplimentare


def save_history(target_dir: pathlib.Path, move_records: List[Dict]) -> None:
    """
    Salvează în fișierul JSON istoricul de mutări.

    :param target_dir: Directorul țintă unde se află fișierul de istoric.
    :param move_records: Lista de dicționare cu cheile 'original' și 'new'.
    """
    history_file = target_dir / ".organizator_history.json"
    # Asigură că directorul există
    target_dir.mkdir(parents=True, exist_ok=True)
    # Scrie lista de dicționare ca JSON
    try:
        with history_file.open("w", encoding="utf-8") as f:
            json.dump(move_records, f, ensure_ascii=False, indent=4)
    except Exception as e:
        # În caz de eroare, logăm și aruncăm excepția
        log_action(target_dir, f"Eroare la salvarea istoricului: {e}")
        raise


def load_history(target_dir: pathlib.Path) -> List[Dict]:
    """
    Încarcă din fișierul JSON istoricul de mutări.

    :param target_dir: Directorul țintă unde se află fișierul de istoric.
    :return: Lista de dicționare cu cheile 'original' și 'new'.
    """
    history_file = target_dir / ".organizator_history.json"
    if not history_file.exists():
        return []
    try:
        with history_file.open("r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, list):
                return data
            else:
                log_action(target_dir, "Fișierul de istoric nu conține o listă. Restabilire la listă goală.")
                return []
    except Exception as e:
        log_action(target_dir, f"Eroare la încărcarea istoricului: {e}. Restabilire la listă goală.")
        return []


def log_action(target_dir: pathlib.Path, message: str) -> None:
    """
    Adaugă o linie de jurnal cu data și ora curentă.

    :param target_dir: Directorul țintă unde se află fișierul de log.
    :param message: Mesajul de log.
    """
    log_file = target_dir / "organizator.log"
    target_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {message}"
    try:
        with log_file.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception as e:
        # Dacă nu se poate scrie în log, afișăm pe stderr
        import sys
        sys.stderr.write(f"Nu s-a putut scrie în jurnal: {e}\n")


def undo_moves(target_dir: pathlib.Path) -> Tuple[int, List[str]]:
    """
    Restaurează fișierele la locațiile originale pe baza istoricului,
    înregistrează acțiunile și golește fișierul de istoric.

    :param target_dir: Directorul țintă unde se află fișierul de istoric.
    :return: Numărul de fișiere restaurate și lista lor de căi.
    """
    history_file = target_dir / ".organizator_history.json"
    if not history_file.exists():
        return 0, []

    try:
        with history_file.open("r", encoding="utf-8") as f:
            records = json.load(f)
    except Exception as e:
        log_action(target_dir, f"Eroare la încărcarea istoricului pentru undo: {e}. Nu se pot restaura fișiere.")
        return 0, []

    restored_paths = []
    for record in records:
        original = pathlib.Path(record.get("original"))
        new = pathlib.Path(record.get("new"))
        if not new.exists():
            log_action(target_dir, f"Fișierul {new} nu există. Salt peste restaurare.")
            continue
        # Asigură că directorul original există
        original.parent.mkdir(parents=True, exist_ok=True)
        dest_path = original
        if dest_path.exists():
            dest_path = utils.get_unique_path(dest_path)
            log_action(target_dir, f"Calea {original} există deja. Se salvează ca {dest_path}.")
        try:
            new.rename(dest_path)
            restored_paths.append(str(dest_path))
            log_action(target_dir, f"Restaurat {new} -> {dest_path}")
        except Exception as e:
            log_action(target_dir, f"Eroare la restaurarea {new} -> {dest_path}: {e}")

    # Golește fișierul de istoric
    try:
        history_file.unlink()
    except Exception as e:
        log_action(target_dir, f"Eroare la ștergerea fișierului de istoric: {e}")

    return len(restored_paths), restored_paths
