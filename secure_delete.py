#!/usr/bin/env python3
"""Securely overwrite and delete a file (cross-platform fallback).

Usage examples:
  python secure_delete.py document.pdf
  python secure_delete.py document.pdf --passes 5 --yes
"""

import argparse
import os
import platform
import secrets

try:
    from tqdm import tqdm
except Exception:
    tqdm = None
import shutil
import stat
import subprocess
import sys
import logging

CHUNK = 64 * 1024


def use_sdelete(path, passes):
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
    size = os.path.getsize(path)
    os.chmod(path, stat.S_IWUSR | stat.S_IRUSR)
    with open(path, "r+b", buffering=0) as f:
        for i in range(max(0, passes - 1)):
            pattern = b"\x00" if (i % 2) == 0 else b"\xff"
            f.seek(0)
            remaining = size
            if progress and tqdm:
                bar = tqdm(
                    total=size, unit="B", unit_scale=True, desc=f"pass {i+1}/{passes}"
                )
            else:
                bar = None

            while remaining > 0:
                to_write = min(CHUNK, remaining)
                f.write(pattern * to_write)
                remaining -= to_write
                if bar:
                    bar.update(to_write)
            if bar:
                bar.close()
            f.flush()
            os.fsync(f.fileno())

        # final pass: random
        f.seek(0)
        remaining = size
        if progress and tqdm:
            bar = tqdm(
                total=size,
                unit="B",
                unit_scale=True,
                desc=f"pass {passes}/{passes} (random)",
            )
        else:
            bar = None
        while remaining > 0:
            to_write = min(CHUNK, remaining)
            f.write(os.urandom(to_write))
            remaining -= to_write
            if bar:
                bar.update(to_write)
        if bar:
            bar.close()
        f.flush()
        os.fsync(f.fileno())

    # rename file to a random name (hides original filename)
    p = os.path.abspath(path)
    dirn = os.path.dirname(p) or "."
    rnd = "".join(
        secrets.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(12)
    )
    newpath = os.path.join(dirn, rnd)
    try:
        os.replace(p, newpath)
    except OSError:
        newpath = p

    # finally, unlink
    try:
        os.remove(newpath)
    except OSError:
        # try original path if replace failed
        if newpath != p:
            os.remove(p)


def secure_delete(path, passes=3, confirm=True, progress=False):
    if os.path.islink(path):
        raise ValueError("Refuse to operate on symbolic links")
    if os.path.isdir(path):
        raise ValueError("Refuse to operate on directories")
    if not os.path.exists(path):
        raise FileNotFoundError(path)

    system = platform.system()

    if system == "Windows":
        ok = use_sdelete(path, passes)
        if ok:
            return

    if system == "Linux":
        ok = use_shred(path, passes)
        if ok:
            return

    # macOS / fallback
    # warn about SSD/APFS and modern FS like APFS where overwriting may not remove copies
    if system == "Darwin":
        logging.warning(
            "AVERTISSEMENT : Sur macOS (APFS/SSD) l'écrasement multiple ne garantit pas l'effacement physique."
        )

    python_overwrite(path, passes, progress=progress)


def enforce_size_threshold(path, threshold_mb: int, yes_flag: bool):
    """Enforce safety threshold: raise ValueError if file larger than threshold and yes_flag is False."""
    if threshold_mb is None or threshold_mb <= 0:
        return
    size = os.path.getsize(path)
    limit = threshold_mb * 1024 * 1024
    if size > limit and not yes_flag:
        raise ValueError(
            f"Fichier trop volumineux ({size} bytes) - passer --yes pour confirmer ou réduire le seuil."
        )


def main():
    parser = argparse.ArgumentParser(
        description="Écrase puis supprime définitivement un fichier."
    )
    parser.add_argument("file", help="Chemin du fichier à supprimer")
    parser.add_argument(
        "--passes", type=int, default=3, help="Nombre de passes 00/FF (défaut : 3)"
    )
    parser.add_argument(
        "--yes", action="store_true", help="Ne pas demander de confirmation"
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="count",
        default=0,
        help="Increase verbosity (more -v for more detail)",
    )
    parser.add_argument("--log", help="Write logs to FILE")
    parser.add_argument(
        "--progress",
        action="store_true",
        help="Show per-pass progress bar (tqdm required)",
    )
    parser.add_argument(
        "--safety-threshold",
        type=int,
        default=100,
        help="Taille (en MiB) au-dessus de laquelle une confirmation explicite (--yes) est requise (défaut: 100)",
    )
    args = parser.parse_args()

    # configure logging
    level = logging.INFO
    if args.verbose >= 2:
        level = logging.DEBUG
    elif args.verbose == 1:
        level = logging.INFO
    handlers = [logging.StreamHandler()]
    if args.log:
        try:
            fh = logging.FileHandler(args.log)
            handlers.insert(0, fh)
        except OSError:
            print(f"Impossible d'écrire dans le fichier de log : {args.log}")
            sys.exit(1)
    logging.basicConfig(
        level=level, handlers=handlers, format="%(levelname)s: %(message)s"
    )

    if args.passes < 1:
        logging.error("Erreur : --passes doit être >= 1")
        sys.exit(1)

    path = os.path.abspath(args.file)

    if not os.path.isfile(path):
        logging.error(f"Erreur : fichier introuvable : {path}")
        sys.exit(1)

    # safety threshold enforcement: require --yes for large files
    try:
        enforce_size_threshold(path, args.safety_threshold, args.yes)
    except ValueError as e:
        logging.error(str(e))
        sys.exit(2)

    if not args.yes:
        logging.warning("ATTENTION : cette opération est destructive.")
        logging.info(f"Fichier : {path}")
        confirmation = input("Tapez DELETE pour continuer : ")
        if confirmation != "DELETE":
            logging.info("Opération annulée.")
            sys.exit(0)

    try:
        secure_delete(
            path, passes=args.passes, confirm=not args.yes, progress=args.progress
        )
    except PermissionError:
        logging.error("Erreur : permissions insuffisantes.")
        sys.exit(1)
    except FileNotFoundError:
        logging.error(f"Erreur : fichier introuvable : {path}")
        sys.exit(1)
    except ValueError as e:
        logging.error(f"Erreur : {e}")
        sys.exit(1)
    except OSError as e:
        logging.error(f"Erreur système : {e}")
        sys.exit(1)

    logging.info("Fichier supprimé.")


if __name__ == "__main__":
    main()
