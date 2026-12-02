# Demo Repo — ReproAudit-GL

Petit artefact Python **volontairement ré-exécutable**, utilisé pour la démonstration de `ReproAudit-GL` (INF4027, Groupe 15).

## Installation

Aucune dépendance tierce. Python 3.11+ suffit.

```bash
# optionnel si vous clonez ailleurs
python3 -m venv .venv
source .venv/bin/activate
```

## Usage

```bash
python main.py
```

Le script fixe une graine (`random.seed(42)`) et écrit `results/out.txt`.

## Dataset

Un échantillon minimal est fourni dans `data/sample.csv`.

## Results

- Sortie attendue : `results/out.txt` (contenu `ok`)
- Ce dépôt de démonstration n'a pas de DOI autonome ; il est inclus dans l'archive du projet complet.

## Auditer ce dépôt avec ReproAudit-GL

```bash
reproaudit audit ./examples/demo_repo
# ou sans Docker :
reproaudit audit ./examples/demo_repo --skip-sandbox
```

**Niveau attendu avec Docker + cache chaud :** N2 ou N3.  
**Sans Docker :** niveau `not_evaluable` (C9 non exécuté) — normal.
