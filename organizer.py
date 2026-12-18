import pathlib
import config
import utils
import categorizer
import history
import reporter

def run_organizer(target_dir: pathlib.Path, apply: bool, options: dict) -> None:
    """
    Execută procesul de organizare a fișierelor din `target_dir`.

    :param target_dir: Directorul ce trebuie scanat.
    :param apply: Dacă True se mută fișierele, dacă False se afișează preview.
    :param options: Dicționar cu opțiunile de filtrare și configurare.
    """
    # Extragem opțiunile de filtrare cu valori implicite
    category_filter = options.get("category_filter")
    exclude_exts = set(options.get("exclude_exts", []))
    min_bytes = options.get("min_bytes")
    max_bytes = options.get("max_bytes")

    # Calea de bază pentru destinație (folderul implicit)
    base_dest_dir = target_dir / config.DEFAULT_TARGET_DIR

    preview_list: list[dict[str, str | int | str]] = []
    move_records: list[dict[str, str]] = []

    for item in target_dir.iterdir():
        # R1: ignorăm subdirectoarele existente
        if item.is_dir():
            continue

        # Nu mutăm fișierele de sistem (log și istoric)
        if item.name in ("organizator.log", ".organizator_history.json"):
            continue

        # R2: filtrăm fișierele
        if not categorizer.should_process_file(
            item,
            category_filter,
            exclude_exts,
            min_bytes,
            max_bytes,
        ):
            continue

        # Determinăm destinația
        dest_path = categorizer.get_destination_path(base_dest_dir, item)
        if dest_path is None:
            continue

        # R3: rezolvăm coliziunile
        unique_dest = utils.get_unique_path(dest_path)

        record = {
            "source": str(item),
            "target_subfolder": str(unique_dest.parent.relative_to(base_dest_dir)),
            "size": item.stat().st_size,
            "category": unique_dest.parent.parent.name,
        }
        preview_list.append(record)

        if apply:
            # Creăm directoarele necesare
            unique_dest.parent.mkdir(parents=True, exist_ok=True)
            try:
                item.rename(unique_dest)
                history.log_action(target_dir, f"Mutat {item} -> {unique_dest}")
                move_records.append({"original": str(item), "new": str(unique_dest)})
            except Exception as e:
                history.log_action(target_dir, f"Eroare la mutarea {item} -> {unique_dest}: {e}")

    if not apply:
        # R4: afișăm preview și sumar dry‑run
        try:
            reporter.print_preview(preview_list)
            reporter.print_summary(preview_list, dry_run=True)
        except Exception as e:
            print(f"Eroare la afișarea preview: {e}")
    else:
        # R5: salvăm istoria și raportăm
        history.save_history(target_dir, move_records)
        try:
            reporter.print_summary(move_records, dry_run=False)
        except Exception as e:
            print(f"Eroare la raportare: {e}")
