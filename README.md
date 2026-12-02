# ReproAudit-GL

**Outil d'audit automatique de la ré-exécutabilité technique des artefacts de recherche en génie logiciel (Python).**

Workshop **INF4027** — *Génie logiciel à l'ère de l'intelligence artificielle*  
Groupe 15 — Université de Yaoundé I  
Version outil : `0.1.1` · Grille : `grid-v0.9`

Archive du projet : [DOI conceptuel Zenodo (toutes les versions)](https://doi.org/10.5281/zenodo.24741330) · [version v0.1.1](https://doi.org/10.5281/zenodo.24742942)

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
| C8, C9, C11, C12 | Build, exécution et stabilité observée (Docker) |
| C10 | Déterminisme statique et portabilité |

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
- **Docker** (nécessaire pour évaluer les critères dynamiques C8, C9, C11 et C12)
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

Le dépôt `examples/demo_repo/` est un petit projet Python contrôlé pour la démonstration (README, licence, Dockerfile, graine et `reproaudit.yml`). Il ne possède pas de DOI autonome : il est inclus dans l'archive du projet complet.

**Audit complet avec Docker (démo recommandée) :**

```bash
source .venv/bin/activate
```

```bash
docker info
```

Si l'image n'est pas encore en cache, la télécharger avant la démo :

```bash
docker pull python:3.11-slim
```

Puis lancer l'audit sans `--skip-sandbox` :

```bash
reproaudit audit ./examples/demo_repo -o ./audit_output_demo
```

**Analyse statique seulement (ne démontre pas l'exécution Docker) :**

```bash
reproaudit audit ./examples/demo_repo --skip-sandbox -o ./audit_output_demo
```

**Ou script unique :**

```bash
./run_experiment.sh
```

**Résultat attendu :**

| Mode | Niveau typique |
|------|----------------|
| `--skip-sandbox` | `not_evaluable` (C9 n'a pas été exécuté) |
| Docker disponible | dépend des résultats réels de C8, C9, C11 et C12 ; ne pas annoncer N2/N3 avant d'avoir vérifié le rapport |

Pour la démo Docker, vérifier dans `sandbox_evidence.json` le build, les deux codes de sortie et les empreintes des sorties. Un simple `docker info` réussi ne prouve pas encore que l'audit complet a réussi.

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

### Interface web locale (prototype)

Le prototype propose aussi une interface graphique locale, sans dépendance web supplémentaire :

```bash
reproaudit web
```

Ouvre ensuite `http://127.0.0.1:8765` dans ton navigateur. Tu peux choisir un dossier ou ZIP local, ou un dépôt GitHub HTTPS. L'audit Docker complet est activé par défaut ; décoche l'option uniquement pour une analyse statique. Les rapports et preuves restent enregistrés dans un nouveau sous-dossier de `audit_output_web/`.

Le serveur écoute uniquement sur `127.0.0.1` et accepte les URL HTTPS de `github.com` seulement. Arrête-le avec `Ctrl+C`. Cette interface est un prototype mono-utilisateur, pas un service à exposer sur Internet.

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

1. Vérifier `docker info` et précharger `python:3.11-slim` si nécessaire.
2. Démarrer l'enregistrement, activer le venv et lancer l'audit **sans** `--skip-sandbox`.
3. Montrer le build, les deux codes de sortie et les empreintes dans le terminal.
4. Ouvrir `audit_output_demo/audit_report.html` et montrer les critères, leurs preuves et la couverture.
5. Rappeler : *« on mesure la ré-exécutabilité technique, pas la science »*

Une vidéo de secours peut être utilisée si le PC de soutenance est capricieux ; préciser qu'il s'agit d'un enregistrement antérieur et ne pas la présenter comme une exécution live.

---

## 12. Contenu à intégrer au rapport final

Le cas pratique doit présenter le problème visé, la conception de l'outil, le protocole de démonstration, les résultats effectivement observés, leurs limites et les menaces à la validité. Ne pas présenter comme résultats une exécution Docker simulée ou un audit avec `--skip-sandbox`. Le guide de rédaction et les tableaux à compléter sont dans [`soutenance/CONTENU_RAPPORT_FINAL_CAS_PRATIQUE.md`](soutenance/CONTENU_RAPPORT_FINAL_CAS_PRATIQUE.md).

## 13. Aide rapide dépannage

| Problème | Cause probable | Solution |
|----------|----------------|----------|
| `reproaudit: command not found` | `.venv` non activé | `source .venv/bin/activate` |
| `Could not resolve host: github.com` | Pas de DNS / Internet | Vérifier le réseau, ou auditer en local |
| `permission denied` sur `/var/run/docker.sock` | Session utilisateur sans groupe Docker actif | `sudo usermod -aG docker "$USER"`, puis déconnexion/reconnexion complète ; vérifier `id -nG` et `docker info` |
| Traceback collé dans le terminal | Texte collé par erreur | `Ctrl+C`, nouveau terminal, coller **une seule** commande |
| Niveau `not_evaluable` | Sandbox non exécutée ou C9 non concluant | Vérifier le motif et la couverture dans le rapport ; ne pas présenter une analyse `--skip-sandbox` comme exécution complète |
| `xdg-open` / Broken pipe | Navigateur Linux | Ouvrir le `.html` depuis Cursor ou avec `firefox` |

---

**Groupe 15 — INF4027 · ReproAudit-GL**  
*Cas pratique : méthodologie de recherche scientifique en génie logiciel.*
