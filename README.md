# ReproAudit-GL

**Outil d'audit automatique de la ré-exécutabilité technique des artefacts de recherche en génie logiciel (Python).**

Workshop **INF4027** — *Génie logiciel à l'ère de l'intelligence artificielle*  
Groupe 15 — Université de Yaoundé I  
Version outil : `0.1.1` · Grille : `grid-v0.9`

Archive du projet : [DOI Zenodo (toutes les versions)](https://doi.org/10.5281/zenodo.24741330) · [version v0.1.0](https://doi.org/10.5281/zenodo.24741331)

---

## 1. Qu'est-ce que c'est ?

Beaucoup de dépôts liés à des articles ou mémoires sont publiés sur GitHub, mais sont difficiles à **relancer** : README incomplet, dépendances floues, pas de commande d'exécution, environnement non reproductible.

**ReproAudit-GL** prend un dépôt en entrée et produit un **rapport d'audit** avec preuves :

- documentation et structure ;
- dépendances et version Python ;
- tentative d'exécution isolée (Docker), deux fois ;
- états par critère, niveau **N0–N3**, score indicatif.

### Ce que l'outil EST

- un **assistant** pour l'évaluateur humain ;
- un collecteur de **preuves techniques vérifiables** ;
- le **cas pratique** du chapitre scientifique du Groupe 15.

### Ce que l'outil N'EST PAS

- un juge de la qualité scientifique d'un article ;
- un attributaire de badges ACM ;
- une preuve que les résultats de l'article sont « vrais ».

> Terminologie ACM : l'outil mesure surtout la **ré-exécutabilité technique**, préalable à la reproductibilité.

---

## 2. Comment ça fonctionne ?

Pipeline en 4 modules (CLI Typer) :

```text
Entrée (dossier / URL Git / .zip)
        │
        ▼
┌───────────────────┐
│ Module 1 — Statique│  README, licence, AST, graines, DOI…
└─────────┬─────────┘
          ▼
┌───────────────────┐
│ Module 2 — Deps    │  requirements, épinglage, image Python
└─────────┬─────────┘
          ▼
┌───────────────────┐
│ Module 3 — Docker  │  install + exécution ×2 + SHA-256
└─────────┬─────────┘
          ▼
┌───────────────────┐
│ Module 4 — Score   │  C1–C12, N0–N3, JSON / MD / HTML
└───────────────────┘
```

| Critère (extrait) | Idée |
|-------------------|------|
| C1–C4 | Documentation, licence, structure, archivage |
| C5–C7 | Environnement et dépendances |
| C8–C12 | Build, exécution, déterminisme, stabilité |

**Niveaux :**

| Niveau | Signification |
|--------|----------------|
| **N3** | Ré-exécutable et stable |
| **N2** | Ré-exécutable |
| **N1** | Documenté, non exécuté |
| **N0** | Non exploitable |
| **not_evaluable** | Impossible de juger (ex. pas de Docker, GPU…) |

Chaque rapport contient aussi la section **« Ce que cet audit ne vérifie pas »**.

---

## 3. Prérequis

- Python **3.11+**
- `git` (pour les URL GitHub)
- **Docker** (optionnel mais recommandé pour N2/N3)
- Connexion Internet (pour cloner une URL GitHub)

---

## 4. Installation

Ouvre un terminal et exécute **uniquement** ces commandes :

```bash
cd "/home/champy/Desktop/INF_M1 _Sécu/INF M1 Sécu /INF4027/TP"
```

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install -e ".[dev]"
```

Tu dois voir `(.venv)` devant ton prompt.  
Vérifie :

```bash
reproaudit --help
```

> **Important :** à chaque nouveau terminal, refaire `source .venv/bin/activate`, sinon tu auras `reproaudit: command not found`.

---

## 5. Comment tester ? (guide détaillé)

### 5.1. Test A — Dépôt de démonstration (local)

Le dépôt `examples/demo_repo/` est un petit projet Python volontairement bien formé (README, licence, Dockerfile, graine, `reproaudit.yml`).

**Sans Docker (toujours possible) :**

```bash
source .venv/bin/activate
```

```bash
reproaudit audit ./examples/demo_repo --skip-sandbox -o ./audit_output_demo
```

**Avec Docker (quand le démon tourne) :**

```bash
reproaudit audit ./examples/demo_repo -o ./audit_output_demo
```

**Ou script unique :**

```bash
./run_experiment.sh
```

**Résultat attendu :**

| Mode | Niveau typique |
|------|----------------|
| `--skip-sandbox` | `not_evaluable` (normal : C9 non exécuté) |
| Docker OK | **N2** ou **N3** |

Ouvre le rapport :

- dans Cursor : fichier `audit_output_demo/audit_report.html`
- ou : `firefox ./audit_output_demo/audit_report.html`

---

### 5.2. Test B — Dépôt GitHub en ligne

Remplace l'URL par **ton** dépôt (ex. `https://github.com/Champy237/COFESTI_2026`) :

```bash
source .venv/bin/activate
```

```bash
reproaudit audit https://github.com/TON-COMPTE/TON-REPO --skip-sandbox -o ./audit_output_github
```

Exemple public de test :

```bash
reproaudit audit https://github.com/pypa/sampleproject --skip-sandbox -o ./audit_output_github
```

**Conditions :**

1. Internet fonctionne (`ping -c 2 github.com`)
2. Le dépôt est **public** (ou tu es authentifié pour un dépôt privé)
3. Le lien est correct (ouvre-le dans le navigateur pour vérifier)

**Si tu as `Could not resolve host: github.com` :**  
ce n'est pas un bug de ReproAudit — c'est le DNS/réseau.  
Solution de secours : clone à la main, puis audite en local :

```bash
git clone https://github.com/TON-COMPTE/TON-REPO
reproaudit audit ./TON-REPO --skip-sandbox -o ./audit_output_github
```

---

### 5.3. Test C — Fichier ZIP

**Créer un zip de la démo :**

```bash
source .venv/bin/activate
```

```bash
cd examples && zip -r /tmp/demo_repo.zip demo_repo && cd ..
```

**Auditer le zip :**

```bash
reproaudit audit /tmp/demo_repo.zip --skip-sandbox -o ./audit_output_zip
```

Tu peux aussi auditer **n'importe quelle archive `.zip`** d'un artefact Python :

```bash
reproaudit audit /chemin/vers/mon_artefact.zip --skip-sandbox -o ./audit_output_zip
```

L'outil extrait l'archive de façon sécurisée (protection *zip slip*) puis lance l'audit.

---

## 6. Que produit un audit ?

Dans le dossier de sortie (`-o`), tu trouves :

| Fichier | Rôle |
|---------|------|
| `audit_report.html` | Rapport lisible (soutenance) |
| `audit_report.md` | Version Markdown |
| `audit_report.json` | Version machine |
| `static_evidence.json` | Preuves Module 1 |
| `dependency_evidence.json` | Preuves Module 2 |
| `sandbox_evidence.json` | Preuves Module 3 |

Dans le terminal : résumé des modules + tableau des critères C1–C12 + niveau + score.

---

## 7. Options de la commande `audit`

```bash
reproaudit audit <cible> [OPTIONS]
```

| Option | Description |
|--------|-------------|
| `-o` / `--output` | Dossier de sortie (défaut : `./audit_output`) |
| `--skip-sandbox` | Pas de Docker (analyse + scoring seulement) |
| `-c` / `--command` | Force la commande d'exécution |
| `--offline` | Mode hors ligne (images/wheels déjà en cache) |
| `--build-timeout` | Timeout construction Docker (défaut 300 s) |
| `--run-timeout` | Timeout exécution (défaut 60 s) |
| `--config` | Fichier `reproaudit.yml` externe |

Aide :

```bash
reproaudit audit --help
```

---

## 8. Tests automatiques (qualité du code)

```bash
source .venv/bin/activate
pytest
ruff check reproaudit tests
```

Attendus : tests verts + `All checks passed`.

---

## 9. Structure du projet

```text
INF4027/TP/
├── README.md                          ← ce fichier
├── cahier_des_charges_techniques_…md  ← spécification
├── conception/                        ← phases de conception 1–6
├── pyproject.toml
├── run_experiment.sh                  ← script de démo / réplication
├── reproaudit/                        ← code de l'outil
│   ├── cli.py                         ← interface ligne de commande
│   ├── pipeline.py                    ← orchestrateur
│   ├── static_analyzer.py             ← Module 1
│   ├── dependency_analyzer.py         ← Module 2
│   ├── sandbox_runner.py              ← Module 3 (Docker)
│   ├── scoring.py                     ← Module 4a (grille)
│   ├── report_generator.py            ← Module 4b (rapports)
│   └── templates/report.html.j2
├── examples/demo_repo/                ← dépôt de démonstration
└── tests/                             ← tests pytest
```

Documents de conception : voir [`conception/`](conception/).

---

## 10. Limites du MVP

- Langage cible : **Python** (`.py` et notebooks `.ipynb`)
- GPU / données propriétaires / clés API → **Non évaluable**
- Sans Docker → critères d'exécution souvent **Non évaluable**
- Module LLM (RF-09/10) : optionnel, pas encore dans le MVP
- Mode offline : uniquement si images Docker + wheelhouse déjà préparés

---

## 11. Démo soutenance (5 minutes) — déroulé conseillé

1. Activer le venv  
2. Lancer `./run_experiment.sh` ou l'audit du `demo_repo`  
3. Montrer le résumé terminal (niveau, score, critères)  
4. Ouvrir `audit_report.html` : 1 critère OK + 1 non évaluable avec raison  
5. Rappeler : *« on mesure la ré-exécutabilité technique, pas la science »*

Enregistrer une **vidéo de secours** si le PC de soutenance est capricieux.

---

## 12. Aide rapide dépannage

| Problème | Cause probable | Solution |
|----------|----------------|----------|
| `reproaudit: command not found` | `.venv` non activé | `source .venv/bin/activate` |
| `Could not resolve host: github.com` | Pas de DNS / Internet | Vérifier le réseau, ou auditer en local |
| Traceback collé dans le terminal | Texte collé par erreur | `Ctrl+C`, nouveau terminal, coller **une seule** commande |
| Niveau `not_evaluable` | Sandbox non exécutée | Normal avec `--skip-sandbox` ; installer Docker pour N2/N3 |
| `xdg-open` / Broken pipe | Navigateur Linux | Ouvrir le `.html` depuis Cursor ou avec `firefox` |

---

**Groupe 15 — INF4027 · ReproAudit-GL**  
*Cas pratique : méthodologie de recherche scientifique en génie logiciel.*
