#!/usr/bin/env bash

set -e

cd "$(dirname "$0")"

echo "========================================"
echo "          SecureDelete"
echo "========================================"
echo

# Vérifier que Python 3 est installé
if ! command -v python3 >/dev/null 2>&1; then
    echo "[ERROR] Python 3 n'est pas installé."
    echo "Installe Python 3.10+ puis relance le script."
    exit 1
fi

# Première exécution : création + installation
if [ ! -x ".venv/bin/python" ]; then

    echo "[INFO] Première exécution détectée."
    echo "[INFO] Création de l'environnement virtuel..."

    python3 -m venv .venv

    if [ $? -ne 0 ]; then
        echo "[ERROR] Impossible de créer l'environnement virtuel."
        exit 1
    fi

    echo "[INFO] Installation des dépendances..."

    .venv/bin/python -m pip install --upgrade pip
    .venv/bin/python -m pip install -r requirements-dev.txt

    if [ $? -ne 0 ]; then
        echo "[ERROR] Installation des dépendances échouée."
        exit 1
    fi

    echo
    echo "[OK] Configuration terminée."
    echo
fi

# Lancer SecureDelete
echo "[INFO] Lancement de SecureDelete..."
echo

exec .venv/bin/python secure_delete.py