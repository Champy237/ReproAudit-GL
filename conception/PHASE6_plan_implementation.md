# Phase 6 — Plan d’implémentation (découpé en sous-phases)

**Statut :** à valider avant d’écrire le code  
**Prérequis :** Phases 1–5 (conception)  
**Règle :** on code **une sous-phase à la fois** ; on ne passe à la suivante que si le critère de fin est vert.

---

## Vue d’ensemble

```text
6.0 Scaffold projet
6.1 Module 1 — Analyse statique / documentaire
6.2 Module 2 — Dépendances
6.3 Module 4 — Scoring + rapports (sur preuves partielles)
6.4 Module 3 — Sandbox Docker (install + run ×2)
6.5 Orchestrateur complet + dépôt démo
6.6 Tests, polish, mode offline démo
6.7 (optionnel) Module 5 LLM
```

Pourquoi cet ordre ?
- 6.1 et 6.2 donnent déjà des preuves sans Docker.
- 6.3 permet d’avoir un **rapport lisible tôt** (utile pour le chapitre / la démo partielle).
- 6.4 est le plus risqué (Docker) : on l’attaque avec le reste déjà stable.
- 6.5–6.6 finalisent le MVP soutenable.

---

## Sous-phase 6.0 — Scaffold du projet

### Objectif
Créer la coquille installable, sans logique d’audit encore.

### À créer
```text
pyproject.toml
README.md
reproaudit/
  __init__.py
  cli.py          # commande `reproaudit audit` (stub)
  models.py       # structures vides / dataclasses
  pipeline.py     # enchaînement stub
tests/
  test_smoke.py
```

### Contenu minimal
- package installable : `pip install -e ".[dev]"`
- CLI Typer : `reproaudit audit --help` fonctionne
- dépendances déclarées (typer, rich, jinja2, nbformat, pyyaml, packaging, docker, gitpython…)

### Critère de fin
- [ ] `reproaudit --help` OK
- [ ] `pytest` lance au moins 1 test smoke vert

**Interdit dans 6.0 :** analyser un dépôt pour de vrai.

---

## Sous-phase 6.1 — Module 1 (statique)

### Objectif
Acquisition + preuves documentaires / AST.

### Fichier principal
`reproaudit/static_analyzer.py`

### Fonctions à couvrir
| Besoin | Détail |
|--------|--------|
| Acquisition | dossier local / clone URL / extrait zip (anti zip-slip) |
| Identité | commit Git ou SHA-256 archive |
| Doc | README, sections Installation / Exécution |
| Licence | LICENSE / CITATION.cff |
| Structure | src/, data/, tests/ (ou équivalents) |
| Commande candidate | depuis README |
| AST | graines (RF-03), chemins absolus |
| Flags | GPU, données/clés, langage hors scope |
| Archivage | DOI / Software Heritage (C4) |

### Critère de fin
- [ ] Sur un petit dépôt local, l’outil affiche / retourne les preuves M1
- [ ] Tests unitaires : détection graine, README, licence

**Interdit dans 6.1 :** Docker, scoring final complet.

---

## Sous-phase 6.2 — Module 2 (dépendances)

### Objectif
Preuves d’environnement.

### Fichier principal
`reproaudit/dependency_analyzer.py`

### Fonctions à couvrir
- détecter `requirements.txt`, `pyproject.toml`, `environment.yml`, `Dockerfile`
- classer deps : épinglée / contrainte / libre
- ratio d’épinglage (C6)
- imports fantômes (C7) via AST + table module→paquet
- lire version Python requise + proposer image cible

### Critère de fin
- [ ] Rapport de preuves M2 sur le dépôt d’exemple
- [ ] Tests : parsing requirements + import non déclaré

**Interdit dans 6.2 :** `pip install` / `docker build`.

---

## Sous-phase 6.3 — Module 4 (scoring + rapports)

### Objectif
Transformer les preuves M1+M2 en états / niveau / fichiers de sortie.  
Les critères Docker (C8, C9, C11, C12) seront `not_evaluable` tant que M3 n’existe pas.

### Fichiers
`reproaudit/scoring.py`  
`reproaudit/report_generator.py`  
`reproaudit/templates/report.html.j2`

### Fonctions à couvrir
- appliquer règles C1–C7, C10 (et C8–C12 → non évaluable si pas de sandbox)
- dériver N0–N3 (Phase 4)
- score indicatif + couverture
- écrire `audit_report.json`, `.md`, `.html`
- section « Ce que cet audit ne vérifie pas »

### Critère de fin
- [ ] `reproaudit audit ./un_depot --skip-sandbox` produit les 3 rapports
- [ ] Tests : N2/N3/N0 et cas C9 non évaluable → hors échelle

**Livrable utile :** démo « analyse seule » déjà montrable.

---

## Sous-phase 6.4 — Module 3 (Docker)

### Objectif
Installation confinée + double exécution.

### Fichier principal
`reproaudit/sandbox_runner.py`

### Fonctions à couvrir
| Étape | Détail |
|-------|--------|
| 3a | build Dockerfile existant ou Dockerfile généré |
| 3a offline | `pip install --no-index --find-links wheelhouse` |
| 3b | run ×2, `network=none`, non-root, quotas |
| Preuves | exit codes, logs, SHA-256 sorties, comparaison C11/C12 |
| Cleanup | supprimer conteneurs / volumes |

### Critère de fin
- [ ] Sur le dépôt démo : build OK + 2 runs + hashes
- [ ] Sans Docker disponible : message clair + critères non évaluables
- [ ] Timeouts construction / exécution configurables et séparés

**Sécurité :** aucun secret monté ; pas de socket Docker dans le conteneur audité.

---

## Sous-phase 6.5 — Orchestrateur + dépôt démo

### Objectif
Pipeline bout-en-bout + exemple pour la soutenance.

### Fichiers
`reproaudit/pipeline.py` (complet)  
`examples/demo_repo/` (petit projet Python volontairement auditable)  
support optionnel de `reproaudit.yml`

### Démo-repo minimal conseillé
- README avec Installation + Usage
- LICENSE
- `requirements.txt` épinglé
- `main.py` déterministe (seed) écrivant un fichier de sortie
- éventuellement `reproaudit.yml` avec `command` + sortie attendue

### Critère de fin
- [ ] Une commande : `reproaudit audit ./examples/demo_repo`
- [ ] Niveau attendu documenté (idéalement N2 ou N3)
- [ ] Cycle démo < 60 s avec cache chaud (objectif CDC)

---

## Sous-phase 6.6 — Tests, polish, offline

### Objectif
Rendre le MVP soutenable et réplicable.

### À faire
- tests pytest M1, M2, scoring (+ smoke sandbox si Docker CI local)
- `ruff` propre sur le package
- mode `--offline` documenté
- README utilisateur (install, usage, limites)
- script/paquet de réplication ébauché (`run_experiment.sh` plus tard)

### Critère de fin
- [ ] `pytest` vert
- [ ] README explique démo offline
- [ ] Rapport contient version outil + version grille

→ Candidat au gel **`tool-v1.0`** (avec la grille déjà figée `grid-v1.0`).

---

## Sous-phase 6.7 — Module 5 LLM (optionnel)

### Objectif
RF-09 / RF-10 pour QR4 — **hors score**.

### Règles
- désactivé par défaut
- journal JSON Lines
- aucune influence sur N0–N3 ni score

### Critère de fin
- [ ] Flag `--llm` documenté
- [ ] Journal d’appels présent
- [ ] Scoring inchangé avec/sans LLM

---

## Ordre de travail recommandé (calendrier court)

| Jour | Sous-phase | Résultat visible |
|------|------------|------------------|
| 1 | 6.0 + début 6.1 | CLI installée |
| 2 | 6.1 terminé + 6.2 | Preuves statiques |
| 3 | 6.3 | Rapports JSON/MD/HTML sans Docker |
| 4–5 | 6.4 | Exécution isolée ×2 |
| 6 | 6.5 + 6.6 | Démo bout-en-bout |
| après | 6.7 | LLM si le temps le permet |

---

## Règles de collaboration

1. **Une sous-phase = une PR / un commit logique** (si vous versionnez).  
2. Pas d’avance sur 6.4 tant que 6.3 ne produit pas de rapport.  
3. Toute ambiguïté de règle → revenir à `PHASE4_grille_evaluation.md`.  
4. Toute ambiguïté d’API CLI → revenir à `PHASE2_entrees_sorties.md`.

---

## Décisions à valider

| ID | Décision | Proposition | Validé ? |
|----|----------|-------------|----------|
| I1 | Découpage 6.0 → 6.6 (+ 6.7 optionnel) | Oui | ☐ |
| I2 | Scoring (6.3) avant Docker (6.4) | Oui | ☐ |
| I3 | Dépôt démo dans `examples/demo_repo/` | Oui | ☐ |
| I4 | On démarre le code seulement à 6.0, sur demande explicite | Oui | ☐ |

---

## Critère de fin du plan Phase 6

Le groupe sait :

1. dans quel ordre on code ;  
2. ce qui est livrable après chaque sous-phase ;  
3. quand on a un MVP démontrable (fin 6.5 / 6.6).

---

## Prochaine action

Répondre :

> Plan d’implémentation validé — commence 6.0

Alors on crée **uniquement** le scaffold (sous-phase 6.0), rien d’autre.
