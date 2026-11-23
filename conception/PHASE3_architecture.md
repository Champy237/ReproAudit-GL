# Phase 3 — Architecture des modules

**Statut :** à valider par le groupe  
**Source :** §3 du cahier des charges  
**Prérequis :** Phases 1 et 2 validées  
**Prochaine étape :** Phase 4 (grille C1–C12 + N0–N3) — seulement après validation

---

## 1. Objectif de cette phase

Décider **qui fait quoi** dans ReproAudit-GL :

- quels modules existent ;
- dans quel ordre ils s’exécutent ;
- ce que chacun reçoit et produit ;
- quels fichiers on créera plus tard (Phase 6).

Toujours **pas de code** ici.

---

## 2. Idée générale

Architecture en **pipeline séquentiel** piloté par un orchestrateur (CLI).

```text
                    ORCHESTRATEUR (CLI Typer)
                              |
        +---------------------+---------------------+
        v                     v                     v
   MODULE 1              MODULE 2              MODULE 3
   Analyse statique      Dépendances           Sandbox Docker
   & documentaire        & environnement       3a Install
                                               3b Exécution ×2
        |                     |                     |
        +---------------------+---------------------+
                              |
                              v
                         MODULE 4
                    Scoring + rapports
                              |
                              v
                    JSON / MD / HTML

   MODULE 5 (optionnel, hors score) — LLM — après le MVP
```

Règle d’or : **chaque module produit des preuves** ; seul le Module 4 décide des états / niveau / score.

---

## 3. Les modules (MVP)

### Module 0 — Orchestrateur (`cli.py` + `pipeline.py`)

**Rôle :** lire les arguments CLI, enchaîner les modules, gérer les erreurs, écrire les sorties.

**Entrée :** cible + options (Phase 2)  
**Sortie :** appel ordonné des modules 1 → 2 → 3 → 4

---

### Module 1 — Collecteur & analyseur statique (`static_analyzer.py`)

**Rôle :** préparer le dépôt et collecter les preuves **sans exécuter** le code du projet audité.

| Fait | Ne fait pas |
|------|-------------|
| Clone / copie / extrait le dépôt | Installer les paquets |
| Lire README, licence, arborescence | Lancer Docker |
| Extraire une commande candidate | Calculer le score |
| AST : graines, chemins absolus | |
| Détecter GPU / données / clés / langage hors scope | |
| Chercher DOI / Software Heritage | |

**Sortie typique (preuves) :**
- chemin local du dépôt + commit/hash
- présence README / licence / dossiers
- commande candidate (si trouvée)
- liste de graines détectées + fichiers/lignes
- chemins absolus détectés
- flags `not_evaluable` (GPU, etc.)
- identifiant d’archivage s’il existe

**Alimente surtout :** C1, C2, C3, C4, C10 (+ indices pour C9)

---

### Module 2 — Analyseur de dépendances (`dependency_analyzer.py`)

**Rôle :** comprendre l’environnement déclaré et choisir l’image Python.

| Fait | Ne fait pas |
|------|-------------|
| Parser `requirements.txt`, `pyproject.toml`, `environment.yml`, `Dockerfile` | Exécuter `pip install` |
| Classer deps : épinglée / contrainte / libre | Lancer les tests |
| Comparer imports AST ↔ paquets déclarés | Scorer |
| Lire la version Python requise | |
| Choisir une image Docker pré-cachée | |

**Sortie typique (preuves) :**
- fichiers d’env détectés
- ratio d’épinglage
- imports fantômes (non déclarés)
- version Python cible + image choisie (ou motif de non-évaluabilité)

**Alimente surtout :** C5, C6, C7 (+ C8 si image indisponible)

---

### Module 3 — Sandbox Docker (`sandbox_runner.py`)

**Rôle :** installer puis exécuter **en isolation**, deux fois.

#### 3a — Installation (code non fiable)

- `Dockerfile` du dépôt **ou** Dockerfile minimal généré
- mode offline : `pip install --no-index --find-links <wheelhouse>`
- timeout de construction **séparé**
- pas de secrets, pas de socket Docker monté

#### 3b — Exécution ×2

- quotas : ~1 Go RAM, 1 vCPU, `network=none`, non-root, caps droppées
- 2 conteneurs **vierges** successifs
- capturer stdout, stderr, code retour, durée
- SHA-256 des artefacts de sortie → comparaison run1 vs run2
- comparaison aux sorties attendues (`reproaudit.yml`) si déclarées
- nettoyage des conteneurs/volumes après extraction des logs

**Sortie typique (preuves) :**
- succès/échec du build + journal
- résultats run1 et run2 (exit code, logs, hashes)
- stabilité (hashes identiques ou non)
- conformité aux sorties attendues (si déclarées)

**Alimente surtout :** C8, C9, C11, C12

**Si `--skip-sandbox` :** ce module est sauté ; C8/C9/C11/C12 → Non évaluable (sandbox désactivée).

---

### Module 4 — Scoring & rapports (`scoring.py` + `report_generator.py`)

**Rôle :** appliquer la grille (Phase 4), dériver N0–N3, écrire les rapports.

| Fait | Ne fait pas |
|------|-------------|
| Attribuer Vérifié / Échec / Non évaluable | Re-analyser le code |
| Calculer niveau + score + couverture | Relancer Docker |
| Générer JSON / MD / HTML | |

**Entrée :** toutes les preuves des modules 1–3  
**Sortie :** fichiers de la Phase 2

---

### Module 5 — LLM (hors MVP immédiat)

**Rôle optionnel :** critères documentaires (RF-09) et/ou suggestion de commande (RF-10).

- **hors score**
- journal JSON Lines obligatoire
- aucune fonction de scoring ne l’appelle

→ prévu **après** le MVP qui marche.

---

## 4. Flux de données (contrat entre modules)

```text
CLI
 └─► Context { target, options }
      └─► M1 → StaticEvidence
           └─► M2 → DependencyEvidence  (utilise aussi StaticEvidence.imports)
                └─► M3 → SandboxEvidence (sauf --skip-sandbox)
                     └─► M4 → AuditReport { criteria, level, score, files }
```

Chaque `*Evidence` est un dictionnaire / objet simple de preuves.  
Le Module 4 est le **seul** endroit où on décide des états de la grille.

---

## 5. Arborescence prévue (à créer en Phase 6)

```text
reproaudit/
  __init__.py
  cli.py                 # Module 0 — Typer
  pipeline.py            # enchaînement
  static_analyzer.py     # Module 1
  dependency_analyzer.py # Module 2
  sandbox_runner.py      # Module 3
  scoring.py             # Module 4a — états / N0–N3 / score
  report_generator.py    # Module 4b — JSON / MD / HTML
  models.py              # structures de preuves & rapport
  templates/
    report.html.j2
examples/
  demo_repo/             # dépôt de démonstration
tests/
  test_static_analyzer.py
  test_dependency_analyzer.py
  test_scoring.py
```

---

## 6. Stack technique (rappel)

| Besoin | Choix |
|--------|-------|
| CLI | Typer + Rich |
| AST / notebooks | `ast`, `nbformat` |
| Dépendances | `packaging`, `tomllib`, `PyYAML` |
| Sandbox | Docker Engine + SDK `docker` |
| Rapports | Jinja2 (HTML), JSON, Markdown |
| Tests | pytest |

---

## 7. Sécurité (ENF-02) — règles d’architecture

1. **Installation ≠ exécution** : deux étapes distinctes.  
2. Installation = code tiers **non fiable** (réseau possible pendant le build).  
3. Exécution = confinement strict (`network=none`, non-root, caps drop, FS root en lecture seule).  
4. Machine de campagne : **jetable**, sans secrets SSH/jetons.  
5. Aucun montage du socket Docker dans le conteneur audité.

---

## 8. Décisions à valider (groupe)

| ID | Décision | Proposition | Validé ? |
|----|----------|-------------|----------|
| A1 | Pipeline séquentiel M1→M2→M3→M4 | Oui | ☐ |
| A2 | Un seul package Python `reproaudit/` | Oui | ☐ |
| A3 | Module 5 LLM après MVP | Oui | ☐ |
| A4 | `--skip-sandbox` autorisé en dev | Oui, mais C8–C12 non évaluables | ☐ |
| A5 | Docker obligatoire pour la campagne & la démo « complète » | Oui | ☐ |

---

## 9. Critère de fin de Phase 3

Le groupe peut expliquer en 1 minute :

1. Qu’est-ce que fait chaque module ?  
2. Dans quel ordre ?  
3. Qui décide du score ? (réponse : **Module 4 seulement**)  
4. Pourquoi Docker est séparé de l’analyse statique ?

---

## 10. Suite

**Ne pas coder tant que cette page n’est pas validée.**

Prochaine phase : **Phase 4 — Grille d’évaluation (C1–C12, états, N0–N3, poids).**
