# Phase 2 — Entrées, sorties et usage

**Statut :** à valider par le groupe  
**Source :** RF-01, RF-05, RF-06, RF-07 du cahier des charges  
**Prérequis :** Phase 1 validée  
**Prochaine étape :** Phase 3 (architecture des modules) — seulement après validation

---

## 1. Objectif de cette phase

Fixer **comment on utilise** ReproAudit-GL :

- quoi donner en entrée ;
- quelle commande lancer ;
- quels fichiers on récupère ;
- à quoi ressemble le rapport.

Pas encore d’architecture interne. Pas encore de code.

---

## 2. Entrées acceptées (RF-01)

L’utilisateur fournit **une seule** cible :

| Type | Exemple | Notes |
|------|---------|--------|
| Dossier local | `./deps/mon-depot` | Prioritaire pour la démo hors ligne |
| URL Git | `https://github.com/org/repo` | Clone temporaire ; on enregistre le commit |
| Archive `.zip` | `artefact.zip` | Extraction sécurisée (anti zip-slip) + taille max |

### Options CLI prévues

| Option | Rôle |
|--------|------|
| `--command "..."` | Force la commande d’exécution |
| `--output DIR` | Dossier où écrire les rapports (défaut : `./audit_output`) |
| `--offline` | Pas de réseau (images Docker + wheels déjà en cache) |
| `--skip-sandbox` | Analyse seule, sans Docker (dev / debug) |
| `--config PATH` | Fichier `reproaudit.yml` externe (optionnel) |

### Fichier optionnel dans le dépôt : `reproaudit.yml`

Exemple de contenu attendu :

```yaml
command: "python main.py"
expected_outputs:
  - path: results/metrics.json
    sha256: "abc123..."   # optionnel
python: "3.11"
```

---

## 3. Résolution de la commande d’exécution (RF-05)

Ordre **strict** :

1. `--command` fourni par l’utilisateur **ou** `command` dans `reproaudit.yml`
2. Commande extraite du README (sections Installation / Usage / Exécution)
3. `pytest` si un dossier/fichier de tests est détecté
4. Sinon → critère d’exécution **Non évaluable**  
   *(aucune commande d’exécution identifiée)*

---

## 4. Commande CLI cible

```bash
# Cas démo (recommandé)
reproaudit audit ./examples/demo_repo

# Cas URL
reproaudit audit https://github.com/org/repo

# Cas avec commande forcée
reproaudit audit ./examples/demo_repo --command "python main.py"

# Analyse sans Docker
reproaudit audit ./examples/demo_repo --skip-sandbox
```

### Affichage terminal (résumé)

À la fin de l’audit, afficher au minimum :

- identifiant du dépôt (chemin / URL + commit ou hash)
- niveau ordinal **N0–N3** (ou « Non évaluable »)
- score indicatif + taux de couverture  
  ex. : `68/100 sur 85 % du périmètre`
- chemin des fichiers de rapport

---

## 5. Sorties produites (RF-07)

Répertoire de sortie (ex. `./audit_output/`) :

| Fichier | Public | Rôle |
|---------|--------|------|
| `audit_report.json` | Machine | Schéma strict, preuves, états |
| `audit_report.md` | Humain | Lecture chapitre / peer review |
| `audit_report.html` | Humain | Démo soutenance (sans serveur) |

Fichiers techniques annexes (optionnels MVP) :

- `run1/` et `run2/` : journaux stdout/stderr et artefacts hashés
- `build.log` : journal d’installation

---

## 6. Contenu logique du rapport

### 6.1 En-tête

- version de l’outil
- date / heure
- cible auditée (URL ou chemin)
- commit Git **ou** SHA-256 de l’archive
- mode (`online` / `offline` / `skip-sandbox`)

### 6.2 Corps — un bloc par critère

Pour **chaque** critère (C1…C12, détaillés en Phase 4) :

| Champ | Valeurs |
|-------|---------|
| `id` | C1, C2, … |
| `status` | `verified` \| `failed` \| `not_evaluable` |
| `evidence` | preuve textuelle (fichier, titre, log, ligne…) |
| `reason` | obligatoire si `not_evaluable` ou utile si `failed` |
| `weight` | poids du critère |

### 6.3 Synthèse

- **niveau** N0 / N1 / N2 / N3 (ou hors échelle si Non évaluable)
- **score_indicatif** (0–100)
- **coverage** (0–1 ou %)
- section obligatoire : **« Ce que cet audit ne vérifie pas »**

---

## 7. Squelette JSON (contrat de sortie)

```json
{
  "tool_version": "0.1.0",
  "grid_version": "grid-v1.0",
  "timestamp": "2026-11-22T22:00:00Z",
  "target": {
    "input": "./examples/demo_repo",
    "commit_or_hash": "a1b2c3d",
    "mode": "offline"
  },
  "criteria": [
    {
      "id": "C1",
      "name": "Structure du README.md",
      "status": "verified",
      "weight": 10,
      "evidence": "Titres détectés: Installation, Usage",
      "reason": null
    }
  ],
  "level": "N2",
  "indicative_score": 72,
  "coverage": 0.90,
  "limitations": [
    "Ne certifie pas la validité scientifique des résultats",
    "Ne couvre pas les expériences GPU"
  ]
}
```

Les règles exactes C1–C12 et N0–N3 seront figées en **Phase 4**.

---

## 8. Scénario de démonstration (5 minutes)

1. Dépôt **déjà cloné** + cache Docker/wheels prêt  
2. Lancer : `reproaudit audit ./examples/demo_repo`  
3. Montrer le résumé terminal (niveau + couverture)  
4. Ouvrir `audit_report.html` :  
   - 1 critère **Vérifié** avec preuve  
   - 1 critère **Échec** ou **Non évaluable** avec raison  
5. Rappeler à voix haute : *« on mesure la ré-exécutabilité technique, pas la science »*

---

## 9. Décisions à valider (groupe)

| ID | Décision | Proposition | Validé ? |
|----|----------|-------------|----------|
| E1 | Commande principale | `reproaudit audit <cible>` | ☐ |
| E2 | Formats de rapport MVP | JSON + MD + HTML | ☐ |
| E3 | Dossier de sortie par défaut | `./audit_output` | ☐ |
| E4 | Démo jour J | dossier local + `--offline` | ☐ |
| E5 | `reproaudit.yml` | supporté dès le MVP | ☐ |

---

## 10. Critère de fin de Phase 2

Le groupe peut répondre sans hésiter :

1. On lance **quelle commande** ?  
2. On donne **quoi** en entrée ?  
3. On obtient **quels fichiers** ?  
4. Qu’affiche-t-on **le jour de la démo** ?

---

## 11. Suite

**Ne pas coder tant que cette page n’est pas validée.**

Prochaine phase : **Phase 3 — Architecture des modules** (qui fait quoi dans le pipeline).
