"""Securely overwrite and delete a file (cross-platform fallback).

Usage examples:
    python secure_delete.py document.pdf
    python secure_delete.py document.pdf --passes 5 --yes
    python secure_delete.py
"""

import argparse
import logging
import os
import platform
import secrets
import shutil
import stat
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog

import tqdm

logger = logging.getLogger(__name__)

CHUNK = 64 * 1024


def use_sdelete(path, passes):
    """Use Microsoft SDelete on Windows if available."""
    exe = shutil.which("sdelete") or shutil.which("sdelete.exe")

    if not exe:
        return False

    cmd = [exe, "-p", str(passes), path]

    try:
        subprocess.run(cmd, check=True)
        return True
    except subprocess.CalledProcessError:
        return False


def use_shred(path, passes):
    """Use GNU shred on Linux if available."""
    exe = shutil.which("shred")

    if not exe:
        return False

    cmd = [exe, "-n", str(passes), "-z", "-u", path]

    try:
        subprocess.run(cmd, check=True)
        return True
    except subprocess.CalledProcessError:
        return False


def python_overwrite(path, passes, progress=False):
    """Overwrite a file using the Python fallback."""
    size = os.path.getsize(path)

    os.chmod(path, stat.S_IWUSR | stat.S_IRUSR)

    with open(path, "r+b", buffering=0) as file:
        # Zero / FF passes
        for i in range(max(0, passes - 1)):
            pattern = b"\x00" if i % 2 == 0 else b"\xff"

            file.seek(0)
            remaining = size

            if progress:
                bar = tqdm.tqdm(
                    total=size,
                    unit="B",
                    unit_scale=True,
                    desc=f"pass {i + 1}/{passes}",
                )
            else:
                bar = None

            while remaining > 0:
                to_write = min(CHUNK, remaining)

                file.write(pattern * to_write)

                remaining -= to_write

                if bar:
                    bar.update(to_write)

            if bar:
                bar.close()

            file.flush()
            os.fsync(file.fileno())

        # Final random pass
        file.seek(0)
        remaining = size

        if progress:
            bar = tqdm.tqdm(
                total=size,
                unit="B",
                unit_scale=True,
                desc=f"pass {passes}/{passes} (random)",
            )
        else:
            bar = None

        while remaining > 0:
            to_write = min(CHUNK, remaining)

            file.write(os.urandom(to_write))

            remaining -= to_write

            if bar:
                bar.update(to_write)

        if bar:
            bar.close()

        file.flush()
        os.fsync(file.fileno())

    # Rename the file before deletion
    original_path = os.path.abspath(path)
    directory = os.path.dirname(original_path) or "."

    random_name = "".join(
        secrets.choice("abcdefghijklmnopqrstuvwxyz0123456789")
        for _ in range(12)
    )

    new_path = os.path.join(directory, random_name)

    try:
        os.replace(original_path, new_path)
    except OSError:
        new_path = original_path

    # Delete the renamed file
    try:
        os.remove(new_path)
    except OSError:
        if new_path != original_path:
            os.remove(original_path)


def secure_delete(path, passes=3, confirm=True, progress=False):
    """Securely delete a single file."""
    if os.path.islink(path):
        raise ValueError("Refuse to operate on symbolic links")

    if os.path.isdir(path):
        raise ValueError("Refuse to operate on directories")

    if not os.path.exists(path):
        raise FileNotFoundError(path)

    system = platform.system()

    if system == "Windows":
        if use_sdelete(path, passes):
            return

    elif system == "Linux":
        if use_shred(path, passes):
            return

    # macOS / Python fallback
    if system == "Darwin":
        logger.warning(
            "AVERTISSEMENT : sur macOS (APFS/SSD), "
            "l'écrasement multiple ne garantit pas "
            "l'effacement physique."
        )

    python_overwrite(
        path,
        passes,
        progress=progress,
    )


def enforce_size_threshold(path, threshold_mb, yes_flag):
    """Require --yes for files larger than the configured threshold."""
    if threshold_mb is None or threshold_mb <= 0:
        return

    size = os.path.getsize(path)
    limit = threshold_mb * 1024 * 1024

    if size > limit and not yes_flag:
        raise ValueError(
            f"Fichier trop volumineux ({size} bytes). "
            "Utilisez --yes pour confirmer."
        )


def choose_files():
    """Open a graphical file picker and return selected files."""
    root = tk.Tk()
    root.withdraw()

    try:
        files = filedialog.askopenfilenames(
            title="Select files to securely delete",
            filetypes=[("All files", "*.*")],
        )
    finally:
        root.destroy()

    return list(files)


def process_file(path, args):
    """Validate, confirm and securely delete one file."""
    path = os.path.abspath(path)

    logger.info("Fichier sélectionné : %s", path)

    # Validate file
    if not os.path.isfile(path):
        logger.error("Fichier introuvable : %s", path)
        return False

    # Safety threshold
    try:
        enforce_size_threshold(
            path,
            args.safety_threshold,
            args.yes,
        )
    except ValueError as error:
        logger.error("%s", error)
        return False

    # Confirmation
    if not args.yes:
        logger.warning("ATTENTION : cette opération est destructive.")
        logger.warning("Fichier : %s", path)

        confirmation = input(
            "Tapez DELETE pour continuer : "
        )

        if confirmation != "DELETE":
            logger.info(
                "Opération annulée pour : %s",
                path,
            )
            return False

    # Secure deletion
    try:
        secure_delete(
            path,
            passes=args.passes,
            confirm=not args.yes,
            progress=args.progress,
        )

    except PermissionError:
        logger.error(
            "Permissions insuffisantes : %s",
            path,
        )
        return False

    except FileNotFoundError:
        logger.error(
            "Fichier introuvable : %s",
            path,
        )
        return False

    except ValueError as error:
        logger.error(
            "Erreur : %s",
            error,
        )
        return False

    except OSError as error:
        logger.error(
            "Erreur système : %s",
            error,
        )
        return False

    logger.info(
        "Fichier supprimé : %s",
        path,
    )

    return True


def main():
    parser = argparse.ArgumentParser(
        description="Écrase puis supprime définitivement un fichier."
    )

    parser.add_argument(
        "file",
        nargs="?",
        help=(
            "Chemin du fichier à supprimer. "
            "Si absent, ouvre un sélecteur de fichiers."
        ),
    )

    parser.add_argument(
        "--passes",
        type=int,
        default=3,
        help="Nombre de passes (défaut : 3)",
    )

    parser.add_argument(
        "--yes",
        action="store_true",
        help="Ne pas demander de confirmation",
    )

    parser.add_argument(
        "-v",
        "--verbose",
        action="count",
        default=0,
        help="Increase verbosity",
    )

    parser.add_argument(
        "--log",
        help="Write logs to FILE",
    )

    parser.add_argument(
        "--progress",
        action="store_true",
        help="Show per-pass progress bar",
    )

    parser.add_argument(
        "--safety-threshold",
        type=int,
        default=100,
        help=(
            "Taille en MiB au-dessus de laquelle "
            "--yes est requis (défaut : 100)"
        ),
    )

    args = parser.parse_args()

    # Validate passes
    if args.passes < 1:
        print("Erreur : --passes doit être >= 1")
        sys.exit(1)

    # Configure logging
    if args.verbose >= 2:
        level = logging.DEBUG
    else:
        level = logging.INFO

    handlers = [logging.StreamHandler()]

    if args.log:
        try:
            handlers.insert(
                0,
                logging.FileHandler(args.log),
            )
        except OSError:
            print(
                f"Impossible d'écrire dans le fichier de log : "
                f"{args.log}"
            )
            sys.exit(1)

    logging.basicConfig(
        level=level,
        handlers=handlers,
        format="%(levelname)s: %(message)s",
    )

    # ==========================================================
    # MODE CLI
    # ==========================================================

    if args.file:
        success = process_file(
            args.file,
            args,
        )

        sys.exit(0 if success else 1)

    # ==========================================================
    # MODE INTERACTIF
    # ==========================================================

    while True:
        print()
        logger.info(
            "Sélectionnez un ou plusieurs fichiers."
        )
        logger.info(
            "Cliquez sur Annuler pour quitter."
        )

        selected_files = choose_files()

        if not selected_files:
            logger.info(
                "Aucun fichier sélectionné."
            )
            logger.info(
                "Fermeture de SecureDelete."
            )
            break

        logger.info(
            "%d fichier(s) sélectionné(s).",
            len(selected_files),
        )

        success_count = 0

        for selected_file in selected_files:
            if process_file(
                selected_file,
                args,
            ):
                success_count += 1

        logger.info(
            "Terminé : %d/%d fichier(s) supprimé(s).",
            success_count,
            len(selected_files),
        )

        logger.info(
            "Vous pouvez sélectionner d'autres fichiers."
        )


if __name__ == "__main__":
    main()