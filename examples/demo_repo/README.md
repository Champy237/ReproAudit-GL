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

Lancer la première commande depuis la racine du projet ReproAudit-GL, avec Docker accessible. Sans Docker, `--skip-sandbox` ne réalise qu'une analyse statique et les critères d'exécution restent non évaluables. Le niveau et le score sont déterminés par les preuves réelles du rapport ; aucun niveau n'est garanti à l'avance.

Le projet ReproAudit-GL complet est archivé sur Zenodo ; cette archive ne constitue pas un DOI autonome pour ce sous-dépôt de démonstration.
