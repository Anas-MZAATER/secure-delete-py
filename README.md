# 🔒 SecureDelete

<p align="center">
  <strong>Effacement sécurisé de fichiers — script Python cross-plateforme</strong><br>
  Windows • Linux • macOS — backend natif ou fallback Python
</p>

<div align="center">

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)]()
[![CI](https://img.shields.io/badge/CI-GitHub%20Actions-2088FF?style=flat-square&logo=github-actions&logoColor=white)]()
[![License](https://img.shields.io/badge/License-MIT-2ea44f?style=flat-square&logo=open-source-initiative&logoColor=white)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-6e7781?style=flat-square&logo=windows-terminal&logoColor=white)]()

</div>

---

## 🛡️ L'illusion de la Corbeille : Pourquoi ce projet ?

> « Je l'ai mis dans la Corbeille et j'ai vidé la Corbeille, donc c'est supprimé à jamais. »

C'est ce que pensent 99 % des utilisateurs. Et c'est totalement faux.

Lorsque vous videz votre Corbeille sous Windows ou macOS, ou que vous utilisez un simple `rm` sous Linux, votre système d'exploitation ne détruit pas les données. Il se contente de retirer le "pointeur" du fichier et de marquer cet espace disque comme "disponible".

Tant que de nouvelles données ne sont pas écrites par-dessus, l'intégralité de vos documents personnels, mots de passe stockés ou photos privées reste présente sur le disque et peut être récupérée en quelques secondes avec n'importe quel logiciel de récupération gratuit.

C'est là qu'intervient SecureDelete : un outil ultra-rapide et sécurisé qui ne se contente pas d'effacer, mais écrase physiquement les données avec des données aléatoires ou des zéros (méthode de réécriture multiple de niveau militaire) avant de détruire définitivement l'accès au fichier.

**Points clés :**

- 🚫 **Anti-Récupération** : Rend la restauration par des logiciels comme Recuva ou PhotoRec impossible.
- 🔗 **Intégration Native** : Utilise automatiquement les meilleurs outils système s'ils sont présents (`sdelete` sur Windows, `shred` sur Linux) et propose un algorithme de rechange Python hautement sécurisé si aucun n'est disponible.
- 🧠 **Sécurité Intelligente** : Refuse d'effacer les dossiers complets ou les liens symboliques par accident, et avertit en cas de fichier trop volumineux.

---

## 🚀 Présentation

`SecureDelete` est un utilitaire pédagogique, léger et portable pour démontrer des techniques d'effacement sécurisé de fichiers.

Il propose un appel à des backends natifs quand disponibles (`sdelete` sur Windows, `shred` sur Linux) et un fallback Python qui réalise plusieurs passes d'écrasement, renommage puis suppression.

Principales fonctionnalités :

- Détection automatique du système d'exploitation et utilisation d'un backend natif si disponible
- Fallback Python : passes 00/FF puis passe finale aléatoire, flush/fsync, renommage et suppression
- CLI moderne : `--passes`, `--yes`, `-v/--verbose`, `--log`, `--progress`
- Protection : refuse les répertoires et les liens symboliques
- Confirmation interactive par défaut et seuil de sécurité configurable

---

## 📑 Table des matières

- [Fonctionnalités](#-fonctionnalit%C3%A9s)
- [Quick Start](#-quick-start)
- [Usage (CLI)](#-usage-cli)
- [Comportement interne](#-comportement-interne)
- [Limitations & Sécurité](#-limitations--s%C3%A9curit%C3%A9)
- [Tests & qualité](#-tests--qualit%C3%A9)
- [Contribuer](#-contribuer)
- [Licence](#-licence)

---

## ✨ Fonctionnalités

- CLI simple et explicite
- Backend natif : `sdelete` (Windows) / `shred` (Linux) quand disponibles
- Fallback Python : multi-pass overwrite (00/FF + aléatoire), os.fsync, renommage aléatoire puis suppression
- Barres de progression facultatives via `tqdm`
- Confirmation interactive (`DELETE`) avec `--yes` pour bypass
- Seuil de sécurité (`--safety-threshold`) demandant confirmation pour gros fichiers

---

## ⚡ Quick Start

### Prérequis

- Python 3.10+
- (Optionnel) `sdelete` sur Windows ou `shred` sur Linux si vous voulez utiliser le backend natif
- (Optionnel) `tqdm` pour afficher la barre de progression

### Installation rapide

```bash
git clone <votre-repo>
cd secure-delete
python -m venv .venv
# Windows PowerShell
.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate
pip install -U pip
pip install -r requirements-dev.txt
```

---

## ▶️ Scripts de lancement

SecureDelete fournit des scripts de lancement adaptés à chaque plateforme afin de simplifier son utilisation.

### 🪟 Windows

Deux scripts sont disponibles :

```text
run.bat
run.ps1
```

Lancement avec CMD :

```cmd
run.bat
```

Ou avec PowerShell :

```powershell
.\run.ps1
```

Les scripts utilisent l'environnement virtuel du projet lorsqu'il existe et évitent de réinstaller inutilement les dépendances à chaque lancement.

### 🐧 Linux

Le script :

```text
run.sh
```

peut être lancé avec :

```bash
./run.sh
```

Si nécessaire, rendez-le exécutable :

```bash
chmod +x run.sh
```

### 🍎 macOS

Le même script Unix peut être utilisé :

```text
run.sh
```

Lancement :

```bash
./run.sh
```

---

## 🛠 Usage (CLI)

```bash
python secure_delete.py <chemin/vers/fichier>             # suppression (défaut : 3 passes)
python secure_delete.py <fichier> --passes 5              # définir nombre de passes
python secure_delete.py <fichier> --yes                   # sans confirmation interactive
python secure_delete.py <fichier> --progress              # montrer barre de progression (tqdm requis)
python secure_delete.py <fichier> --log secure-delete.log  # écrire les logs dans un fichier
```

Options principales :

- `--passes N` : nombre d'écrasements (N≥1). Le script effectue N−1 passes alternant 0x00/0xFF puis une passe finale aléatoire.
- `--yes` : bypass de la confirmation interactive (évite la saisie `DELETE`).
- `-v / --verbose` : augmenter la verbosité (`-vv` pour debug).
- `--progress` : affiche une barre de progression par passe si `tqdm` est installé.
- `--safety-threshold N` : taille en MiB au‑delà de laquelle `--yes` est exigé (par défaut 100).

---

## 🔍 Comportement interne

- Si `sdelete`/`shred` est présent dans le `PATH`, le script l'appelle via `subprocess` (préféré).
- Sinon, fallback : ouverture en `r+b`, plusieurs passes d'écrasement avec `os.fsync`, renommage aléatoire du fichier puis suppression.
- Refuse d'opérer sur des liens symboliques (`ValueError`) et sur des répertoires.
- Gère les erreurs communes (permissions, fichier introuvable) et renvoie des codes d'erreur explicites.

Le programme suit globalement cette logique :

```text
                    Fichier demandé
                           │
                           ▼
                  Vérification du chemin
                           │
              ┌────────────┴────────────┐
              │                         │
         Répertoire ?             Lien symbolique ?
              │                         │
             NON                       NON
              │                         │
              └────────────┬────────────┘
                           ▼
                 Vérification sécurité
                           │
                           ▼
                 Backend natif disponible ?
                    │                 │
                   OUI               NON
                    │                 │
                    ▼                 ▼
             sdelete / shred    Fallback Python
                    │                 │
                    └────────┬────────┘
                             ▼
                         Suppression
```

---

## ⚠️ Limitations & Sécurité

- Sur SSD, APFS, F2FS et autres systèmes COW/snapshots, l'écrasement logique peut ne pas supprimer physiquement les données. Pour ces supports, privilégiez le chiffrement de volume (BitLocker/LUKS/FileVault) ou les outils d'effacement matériel.
- Les sauvegardes, snapshots ou services cloud peuvent garder des copies. Pensez à gérer les sauvegardes et clés de chiffrement.
- La garantie absolue d'effacement physique ne vient qu'avec destruction matérielle ou outils fournis par le fabricant.

---

## ✅ Tests & qualité

Le projet utilise plusieurs outils pour maintenir la qualité du code.

### Tests unitaires

```bash
pytest -q
```

Les tests couvrent notamment :

- le fallback Python ;
- l'écrasement des fichiers ;
- les répertoires ;
- les liens symboliques ;
- le seuil de sécurité ;
- les comportements d'erreur.

### Black

Vérification du formatage :

```bash
black --check .
```

### Ruff

Analyse statique :

```bash
ruff check .
```

### Exécution complète

```bash
black --check .
ruff check .
pytest -q
```

---

## 🤖 CI

Le projet utilise GitHub Actions pour vérifier automatiquement chaque modification.

La CI teste actuellement :

```text
Python 3.10
Python 3.11
```

Pour chaque version, elle :

1. récupère le dépôt ;
2. installe Python ;
3. installe les dépendances de développement ;
4. vérifie le formatage avec Black ;
5. analyse le code avec Ruff ;
6. exécute les tests avec Pytest.

Le pipeline doit réussir avant de considérer une modification comme validée.

---

## 🤝 Contribuer

Voir `CONTRIBUTING.md` pour les instructions complètes. En bref : fork → branch → PR avec tests et checks.

>Pour les changements importants, ajoutez ou modifiez les tests correspondants.

---

## 📄 Licence

MIT — voir le fichier `LICENSE`.

---

## 📚 Ressources

### Outils officiels
- SDelete (Microsoft Sysinternals) : https://learn.microsoft.com/en-us/sysinternals/downloads/sdelete
- GNU shred (Coreutils) : https://www.gnu.org/software/coreutils/manual/html_node/shred-invocation.html
- man shred (Linux) : https://man7.org/linux/man-pages/man1/shred.1.html

### Comprendre les limites réelles
- SSD, TRIM et suppression sécurisée : https://en.wikipedia.org/wiki/Trim_(computing)

### Documentation associée
- Recuva (logiciel de récupération) : https://www.ccleaner.com/recuva
- PhotoRec : https://www.cgsecurity.org/wiki/PhotoRec
- GNU Privacy Guard : https://gnupg.org/
- LUKS / cryptsetup (Linux) : https://gitlab.com/cryptsetup/cryptsetup
> Note importante : GnuPG est un outil de chiffrement et de signature numérique, pas un outil de suppression sécurisée de fichiers. Il est multiplateforme, avec une version Windows officielle via Gpg4win, mais il ne remplace pas `shred`, `sdelete`, ni les mécanismes de chiffrement de volume comme BitLocker, FileVault ou LUKS.


<p align="center">
  <b>Fait avec ❤️ — utilisez avec précaution et testez sur des données non critiques</b>
</p>
