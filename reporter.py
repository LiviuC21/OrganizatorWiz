#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
reporter.py
------------

Biblioteca de raportare pentru operațiile de organizare a fișierelor.
Exportă două funcții principale care afișează pe consolă preview-ul
și sumarul execuției.

"""

from __future__ import annotations

from typing import Dict, List

import utils


def _format_size_mb(bytes_size: int) -> float:
    """
    Converteste dimensiunea exprimată în octeți la megabytes și rotunjește
    la două zecimale, delegând la utilitarul proiectului.

    :param bytes_size: Dimensiunea în octeți.
    :return: Dimensiunea în MB, cu două zecimale.
    """
    return utils.format_size_mb(bytes_size)


def print_preview(plan: List[Dict]) -> None:
    """
    Afișează o listă formatată a fișierelor care ar fi mutate
    în timpul unei execuții dry‑run.

    :param plan: Lista de dicționare, fiecare conținând cel puțin
                 cheile 'source', 'target_subfolder' și 'size'.
    """
    if not plan:
        print("Nicio operație de mutare planificată.")
        return

    header = "PREVIEW - FIȘIERE DE MUTAT"
    print(f"\n{header}\n{'=' * len(header)}")

    # Definim coloanele
    col_source = "Sursa"
    col_target = "Subfolder Destinație"
    col_size = "Dimensiune (MB)"

    # Calculăm lățimea maximă pentru fiecare coloană
    width_source = max(len(col_source), *(len(str(item.get("source", ""))) for item in plan))
    width_target = max(len(col_target), *(len(str(item.get("target_subfolder", ""))) for item in plan))
    width_size = len(col_size)

    # Header
    print(f"{col_source:<{width_source}}  {col_target:<{width_target}}  {col_size:>{width_size}}")
    print(f"{'-' * width_source}  {'-' * width_target}  {'-' * width_size}")

    # Rânduri
    for item in plan:
        source = str(item.get("source", ""))
        target = str(item.get("target_subfolder", ""))
        size_bytes = int(item.get("size", 0))
        size_mb = _format_size_mb(size_bytes)
        print(f"{source:<{width_source}}  {target:<{width_target}}  {size_mb:>{width_size}.2f}")


def print_summary(executed_moves: List[Dict], dry_run: bool) -> None:
    """
    Afișează un sumar pe categorii a fișierelor mutate,
    inclusiv numărul de fișiere și spațiul total ocupat în MB.

    :param executed_moves: Lista de dicționare cu detalii despre fiecare mutare.
    :param dry_run: Indică dacă execuția a fost doar un preview (True) sau reală (False).
    """
    mode = "PREVIEW" if dry_run else "EXECUȚIE"
    header = f"{mode} - SUMARUL MUTĂRILOR"
    print(f"\n{header}\n{'=' * len(header)}")

    if not executed_moves:
        print("Nicio mutare efectuată.")
        return

    # Agregăm datele pe categorii
    stats: Dict[str, Dict[str, int]] = {}
    for move in executed_moves:
        category = str(move.get("category") or move.get("target_subfolder", "necunoscut"))
        size_bytes = int(move.get("size", 0))
        if category not in stats:
            stats[category] = {"count": 0, "bytes": 0}
        stats[category]["count"] += 1
        stats[category]["bytes"] += size_bytes

    # Definim coloanele
    col_category = "Categorie"
    col_count = "Număr Fișiere"
    col_size = "Spațiu Total (MB)"

    width_category = max(len(col_category), *(len(cat) for cat in stats.keys()))
    width_count = len(col_count)
    width_size = len(col_size)

    # Header
    print(f"{col_category:<{width_category}}  {col_count:>{width_count}}  {col_size:>{width_size}}")
    print(f"{'-' * width_category}  {'-' * width_count}  {'-' * width_size}")

    total_files = 0
    total_bytes = 0

    for category in sorted(stats):
        count = stats[category]["count"]
        bytes_sum = stats[category]["bytes"]
        size_mb = _format_size_mb(bytes_sum)
        print(f"{category:<{width_category}}  {count:>{width_count}}  {size_mb:>{width_size}.2f}")
        total_files += count
        total_bytes += bytes_sum

    # Totale generale
    total_size_mb = _format_size_mb(total_bytes)
    print(f"\n{'TOTAL':<{width_category}}  {total_files:>{width_count}}  {total_size_mb:>{width_size}.2f}")


if __name__ == "__main__":
    # Exemplu de testare (necesită fișiere reale pentru a funcționa corect)
    sample_plan = [
        {"source": "/home/user/pics/photo1.jpg", "target_subfolder": "Images", "size": 2048000},
        {"source": "/home/user/docs/report.pdf", "target_subfolder": "Documents", "size": 512000},
    ]
    print_preview(sample_plan)

    sample_moves = [
        {"source": "/home/user/pics/photo1.jpg", "target_subfolder": "Images", "size": 2048000, "category": "Images"},
        {"source": "/home/user/docs/report.pdf", "target_subfolder": "Documents", "size": 512000, "category": "Documents"},
    ]
    print_summary(sample_moves, dry_run=False)
