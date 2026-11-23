# CAHIER DES CHARGES TECHNIQUES — PROJET `ReproAudit-GL`

**Outil d'aide à l'évaluation de la ré-exécutabilité technique des artefacts de recherche en génie logiciel**

**Version 2.0** — remplace la version 1.0. La section 0 liste les changements.

---

## 0. Journal des changements (v1 → v2)

| # | Sujet | v1 | v2 |
| :-- | :--- | :--- | :--- |
| 1 | Positionnement | Outil présenté comme évaluant la « reproductibilité » | Terminologie ACM 2020 précisée : l'outil mesure la **ré-exécutabilité technique** (§1.3) |
| 2 | Thème du workshop | Un seul pilier (DSR + reproductibilité), IA absente | Reproductibilité comme fil conducteur, quatre piliers + IA mobilisés (§1.2, annexe A) |
| 3 | Sortie de l'outil | Score unique sur 100 | **Trois états par critère** (Vérifié / Échec / Non évaluable) avec preuve, niveau ordinal N0–N3 par règles, score indicatif secondaire (§4) |
| 4 | Déterminisme | Code retour 0 = succès | Double exécution + comparaison SHA-256, comparaison aux sorties attendues déclarées (RF-06, C11, C12) |
| 5 | Catégorie « Available » | Reprise telle quelle de l'ACM | Renommée « indicateurs de disponibilité » ; vérification d'un identifiant d'archivage pérenne (RF-08, C4) |
| 6 | Protocole d'évaluation | 2 membres du groupe, strates définies par la variable mesurée, 12 dépôts | Étude **pilote** : évaluateurs externes en aveugle, échantillonnage par provenance, dépôts de calibration, gel du protocole, κ humain–humain d'abord, κ pondéré avec bootstrap, temps humain total (§7) |
| 7 | IA | Absente de l'artefact | Évaluateur LLM exploratoire journalisé (RF-09) et inférence de commande optionnelle hors score (RF-10) |
| 8 | Techniques | Python 3.11 fixé, `.py` seulement, détection de graines partielle, install non confinée, 60 s partout | Version Python lue dans le dépôt, notebooks pris en charge, détection de graines étendue, installation traitée comme non fiable, durées distinguées (§2, §3, §5) |
| 9 | ENF-04 | Score 100/100 sur sa propre grille | Remplacé par une **réplication par un tiers** sur machine vierge (ENF-04) |
| 10 | Workshop | Oral 5–10 min, planning dev-d'abord, pas de plan de chapitre | Oral 20 min + 5 min de démo, rédaction dès la semaine 1, calendrier de peer review, déclaration d'usage de l'IA, contexte africain (§8, §9, annexes) |

---

## 1. Identification et cadre du projet

### 1.1. Identification

* **Intitulé du projet :** `ReproAudit-GL` (Reproducibility Audit for Software Engineering).
* **Cadre académique :** Workshop scientifique INF4027 – *Génie Logiciel à l'ère de l'Intelligence Artificielle*, Master 1 Informatique, Université de Yaoundé I (Groupe 15 : *Méthodologie de recherche scientifique en génie logiciel*).
* **Nature du livrable :** un **chapitre scientifique** (15 à 25 pages) dont `ReproAudit-GL` est le cas pratique, accompagné d'un paquet reproductible et d'une présentation orale. L'outil sert le chapitre, pas l'inverse (voir §8).

### 1.2. Ancrage méthodologique

* **Fil conducteur : la reproductibilité.** Elle traverse les trois méthodes du thème, qui en sont les contextes d'application :
  * **Méthodes expérimentales :** comparaison outil / évaluateurs humains (étude d'évaluation, et non expérience contrôlée au sens strict).
  * **Software analytics :** analyse statique d'un corpus de dépôts (AST, dépendances, métadonnées).
  * **Design Science Research (DSR)** selon le processus en six étapes de Peffers et al. : identification du problème, définition des objectifs, conception et développement de l'artefact, démonstration, évaluation, communication.
* **Place de l'IA :** trois volets, à traiter dans le chapitre (annexe A) : l'IA comme outil du chercheur, l'IA comme objet d'étude (non-déterminisme, modèles fermés), et les nouvelles pratiques et lignes directrices. Le projet l'illustre par un évaluateur LLM exploratoire (RF-09).
* **Standards d'évaluation d'artefacts :** grille inspirée de l'*ACM Artifact Review and Badging* et des *ACM SIGSOFT Empirical Standards* (le standard « Engineering Research » est aussi appelé Design Science).

### 1.3. Positionnement épistémologique (contrainte fondamentale)

* `ReproAudit-GL` **ne certifie pas** la validité scientifique d'un mémoire ou d'un article, et **n'attribue aucun badge ACM**. Il automatise la collecte de **preuves techniques vérifiables** (disponibilité, complétude structurelle, résolution des dépendances, exécutabilité isolée, stabilité des sorties) pour assister l'évaluateur humain.
* **Terminologie (ACM, depuis 2020).** *Répétabilité* : même équipe, même dispositif. *Reproductibilité* : autre équipe, même dispositif. *Réplicabilité* : autre équipe, dispositif différent. L'outil exécute le code d'un tiers sur un dispositif contrôlé : il mesure surtout la **ré-exécutabilité technique**, étape préalable à la reproductibilité. Le chapitre doit le dire explicitement.
* **Honnêteté sur les limites.** Chaque rapport doit dire ce qui reste impossible à vérifier : pertinence scientifique des résultats, dépôts nécessitant un GPU, données propriétaires, langages non pris en charge. Un critère qu'on ne peut pas évaluer est « Non évaluable », jamais noté 0.

---

## 2. Périmètre fonctionnel (MVP Workshop)

Le MVP cible les dépôts de recherche **Python** : scripts `.py` et notebooks `.ipynb`. R, Java et autres langages sont **hors périmètre** et produisent « Non évaluable (langage non pris en charge) ». Cette limite devient un critère d'inclusion du benchmark (§7.2).

### 2.1. Exigences fonctionnelles

| ID | Exigence fonctionnelle | Description opérationnelle | Priorité |
| :--- | :--- | :--- | :--- |
| **RF-01** | **Acquisition du dépôt** | Accepter une URL Git distante (GitHub/GitLab), un répertoire local ou une archive `.zip` (mode hors ligne). Enregistrer l'identifiant de commit (ou le SHA-256 de l'archive). Extraire les archives en refusant les chemins sortants (*zip slip*) et imposer une taille maximale. | Critique |
| **RF-02** | **Audit documentaire et structurel** | Vérifier la présence et la non-vacuité de `README.md`, d'un fichier de licence, d'une arborescence organisée (`src/`, `data/`, `tests/` ou équivalent) et d'instructions d'exécution. | Critique |
| **RF-03** | **Analyse statique de déterminisme et de portabilité** | Parcourir l'AST des `.py` et des cellules de code des `.ipynb` (via `nbformat`). Détecter la fixation des graines : `random.seed`, `numpy.random.seed`, `numpy.random.default_rng(<graine>)`, `RandomState(<graine>)`, `torch.manual_seed`, `torch.cuda.manual_seed(_all)`, `tf.random.set_seed`, arguments `random_state=` et `seed=`, variable `PYTHONHASHSEED`. Signaler les chemins absolus codés en dur (`/home/...`, `/Users/...`, `C:\...`). La détection est heuristique : une graine détectée n'est pas une graine prouvée efficace (voir RF-06). | Élevée |
| **RF-04** | **Audit des dépendances et de l'environnement** | Détecter `requirements.txt`, `pyproject.toml`, `environment.yml`, `Dockerfile`. Calculer le ratio de dépendances épinglées (`==`) par rapport aux versions floues. **Lire la version de Python requise** (`python_requires`, `requires-python`, `.python-version`, `runtime.txt`, image de base du `Dockerfile`) afin de choisir l'image d'exécution. | Critique |
| **RF-05** | **Exécution en bac à sable** | Installer les dépendances puis exécuter une commande de vérification sous quotas de temps et de mémoire. La commande est résolue dans l'ordre suivant : (1) commande fournie par l'utilisateur ou déclarée dans un fichier optionnel `reproaudit.yml` ; (2) commande extraite du README ; (3) tests (`pytest`), si présents. Sans commande résolue : « Non évaluable (aucune commande d'exécution identifiée) ». **L'installation est traitée comme du code non fiable**, au même titre que l'exécution (ENF-02). | Critique |
| **RF-06** | **Traçabilité et stabilité des sorties** | Capturer `stdout`, `stderr`, code retour et durées. **Exécuter deux fois** la commande et comparer les empreintes SHA-256 des artefacts générés (mesure réelle du déterminisme). Quand l'auteur déclare des sorties attendues (fichier et empreinte ou valeur de référence dans `reproaudit.yml`), les comparer. Un code retour 0 seul ne prouve pas que les résultats sont reproduits. | Élevée |
| **RF-07** | **Génération du rapport d'audit** | Produire un rapport où **chaque critère** a un état (Vérifié / Échec / Non évaluable), une preuve et, le cas échéant, une raison. Le rapport donne le niveau ordinal N0–N3 dérivé par règles (§4.3) et un score indicatif avec son **taux de couverture**. Il contient une section obligatoire « Ce que cet audit ne vérifie pas ». Exports : `audit_report.json` (schéma strict) et `audit_report.html` / `.md`. | Critique |
| **RF-08** | **Indicateurs de disponibilité pérenne** | Rechercher un identifiant d'archivage à long terme (DOI Zenodo, Software Heritage, DOI dans `CITATION.cff` ou `.zenodo.json`). En mode hors ligne, détecter la présence de l'identifiant sans le résoudre. Un simple README avec licence sur GitHub ne suffit pas pour ce critère. | Moyenne |
| **RF-09** | **Évaluateur LLM exploratoire (hors score)** | Module optionnel, utilisé pour l'étude (§7.6) : un LLM reçoit le README et l'arborescence (sans le rapport de l'outil) et renseigne les critères documentaires de la grille. Journaliser modèle, version, paramètres, date, hachage du prompt et sortie brute. Ce module n'entre jamais dans le niveau ni dans le score. | Optionnelle |
| **RF-10** | **Inférence assistée de la commande d'exécution (ablation)** | Module optionnel qui propose la commande d'exécution quand RF-05 n'en trouve pas. Désactivé par défaut, hors score, évalué en ablation (avec / sans). Même journalisation que RF-09. | Optionnelle |

---

## 3. Architecture technique et modulaire

L'application adopte une architecture en **pipeline séquentiel modulaire** pilotée par un orchestrateur. L'installation des dépendances et l'exécution sont deux phases distinctes, avec deux niveaux de confinement.

```text
+-----------------------------------------------------------------------+
|                       ORCHESTRATEUR ReproAudit-GL                     |
|                  (CLI Typer ; interface web optionnelle)              |
+-----------------------------------+-----------------------------------+
                                    |
          +-------------------------+-------------------------+
          v                         v                         v
+-------------------+   +-----------------------+   +-------------------+
|     MODULE 1      |   |       MODULE 2        |   |     MODULE 3      |
| Analyseur Statique|   | Analyseur Dépendances |   |  Sandbox Docker   |
|  & Documentaire   |   |    & Environnement    |   | 3a Installation   |
| (.py, .ipynb, AST)|   | (version Python lue)  |   | 3b Exécution x2   |
+---------+---------+   +-----------+-----------+   +---------+---------+
          |                         |                         |
          |  Preuves structurelles  |  Ratio d'épinglage,     |  Logs, exit code,
          |  graines, chemins       |  image cible            |  SHA-256 (2 runs)
          +-------------------------+-------------------------+
                                    |
                                    v
                    +-------------------------------+
                    |           MODULE 4            |
                    | États par critère, niveau     |
                    | N0–N3, score indicatif,       |
                    | rapports (JSON / HTML / MD)   |
                    +-------------------------------+

   MODULE 5 (optionnel, hors score) : évaluateur LLM (RF-09) et inférence
   de commande (RF-10), avec journal d'appels (modèle, version, prompts).
```

### 3.1. Spécification détaillée des modules

1. **Module 1 — Collecteur et Analyseur Statique (`static_analyzer.py`) :**
   * Clone ou extrait le dépôt dans un répertoire temporaire (`/tmp/reproaudit_<uuid>`) et enregistre le commit ou le hachage d'archive.
   * Inspecte le `README.md` par expressions régulières (sections *Installation*, *Usage/Exécution*, *Dataset/Données*, *Results*) et extrait la commande d'exécution candidate.
   * Utilise `ast` sur les `.py` et `nbformat` + `ast` sur les cellules de code des notebooks, sans rien exécuter : graines (liste RF-03), chemins non portables.
   * Détecte les indices de non-évaluabilité : besoin de GPU (`cuda`, `tensorflow-gpu`, image NVIDIA, `--gpus`), jeux de données ou clés d'API externes, langage non pris en charge.
   * Recherche les identifiants d'archivage (RF-08).
2. **Module 2 — Analyseur de Dépendances (`dependency_analyzer.py`) :**
   * Parse `requirements.txt` (`packaging.requirements`), `pyproject.toml` (`tomllib`), `environment.yml` (`PyYAML`) et `Dockerfile`.
   * Classe chaque dépendance : *Épinglée* (`==`), *Contrainte* (`>=`, `~=`) ou *Non contrainte*.
   * Compare les imports de l'AST aux paquets déclarés (dépendances fantômes), en s'appuyant sur `stdlib-list` et une table de correspondance module→paquet (ex. `sklearn` → `scikit-learn`).
   * Détermine la version de Python requise et sélectionne l'image locale correspondante parmi celles pré-cachées. Sans image compatible : « Non évaluable (version Python non disponible) ».
3. **Module 3 — Exécuteur Isolé Docker (`sandbox_runner.py`) :**
   * Pilote Docker via `docker-py`.
   * **3a, installation (non fiable)** : `docker build` si un `Dockerfile` est présent, sinon génération d'un `Dockerfile` minimal sur l'image choisie. En mode hors ligne : `pip install --no-index --find-links <wheelhouse>`. Aucun secret ni socket Docker monté ; ressources limitées ; durée limitée (*timeout* de construction distinct, §5).
   * **3b, exécution** : mémoire `1 Go` (configurable), `1 vCPU`, `network_mode="none"`, utilisateur non-root, `cap_drop=ALL`, `no-new-privileges`, limite de processus, système de fichiers racine en lecture seule avec volume de sortie dédié. La commande est exécutée **deux fois** dans deux conteneurs vierges.
   * Calcule les SHA-256 des fichiers de sortie des deux exécutions et les compare ; compare aussi aux sorties attendues déclarées.
   * Détruit conteneurs et volumes après extraction des journaux.
4. **Module 4 — Moteur de Scoring et Générateur de Rapports (`report_generator.py`) :**
   * Applique la grille gelée (§4), dérive le niveau N0–N3 par règles, calcule le score indicatif et le taux de couverture.
   * Génère `audit_report.json` conforme à un schéma strict et un `audit_report.html` autonome via `Jinja2`.
   * Inclut dans chaque rapport la version de l'outil, le hachage des règles et la version de la grille.
5. **Module 5 — Assistance IA optionnelle (`llm_module.py`) :**
   * Fournisseur interchangeable ; température réglée au minimum, prompts versionnés dans le dépôt.
   * Journal d'appels (JSON Lines) : modèle, version, paramètres, date, hachage du prompt, sortie brute.
   * Isolé du reste du pipeline : aucune fonction du score ne l'appelle.

---

## 4. Grille d'évaluation automatisée

### 4.1. Principe

* La sortie principale est un **vecteur d'états** : chaque critère est **Vérifié**, **Échec** ou **Non évaluable**, avec sa preuve.
* Le **niveau ordinal N0–N3** (§4.3) est dérivé par règles déterministes à partir des états. C'est ce niveau qui est comparé aux évaluateurs humains dans l'étude.
* Le **score sur 100** est un indicateur secondaire de lecture rapide. Il s'accompagne toujours de son taux de couverture et n'est jamais présenté comme un verdict :
  * Vérifié = points du critère ; Échec = 0 ; Non évaluable = critère retiré du dénominateur.
  * Score indicatif = `100 × (points obtenus) / (points des critères évaluables)`.
  * Couverture = `points des critères évaluables / 100`.
  * Exemple d'affichage : « 68/100 sur 85 % du périmètre ; 15 % non évaluable (GPU requis) ».
* **Justification des poids.** Les poids reflètent le poids relatif des preuves : l'exécution vaut davantage que la documentation, parce qu'elle seule établit la ré-exécutabilité. Comme ils restent une convention, une **analyse de sensibilité** est exigée (§7.7).

### 4.2. Critères et règles de mesure

Les catégories A à C s'inspirent des niveaux ACM mais **ne valent pas badge**. La catégorie A est renommée « indicateurs de disponibilité » : le badge ACM *Available* suppose un dépôt d'archivage à long terme, ce que seul C4 approche.

| Catégorie | ID | Critère | Poids | Règle de mesure | Non évaluable si… | Preuve consignée |
| :--- | :-- | :--- | :---: | :--- | :--- | :--- |
| **A. Indicateurs de disponibilité et de documentation** | C1 | Structure du `README.md` | 10 | Présent (+4), section Installation (+3), section Exécution (+3). | — | Titres détectés. |
| | C2 | Licence et métadonnées | 5 | `LICENSE` reconnu ou `CITATION.cff`. | — | Licence identifiée. |
| | C3 | Organisation, données, tests | 10 | Dossiers structurés (+4), échantillon de données ou script de téléchargement (+3), tests (+3). | — | Arborescence synthétique, tailles. |
| | C4 | Archivage pérenne | 5 | Identifiant DOI / Software Heritage détecté (RF-08). | — | Identifiant et emplacement. |
| **B. Environnement et dépendances (statique)** | C5 | Déclaration de l'environnement | 10 | `Dockerfile` (+10) ou fichier de dépendances (+7). | Langage non pris en charge. | Fichiers détectés. |
| | C6 | Épinglage des versions | 10 | `10 × (dépendances épinglées / total)`. | Aucune dépendance déclarée et aucun import tiers. | Paquets non épinglés. |
| | C7 | Complétude des imports | 10 | Aucun import tiers non déclaré. | Fichier de dépendances absent (déjà sanctionné par C5). | Imports manquants. |
| **C. Exécutabilité et stabilité (dynamique)** | C8 | Construction de l'environnement | 10 | `docker build` ou `pip install` réussi. | Mode hors ligne sans cache ; version Python indisponible ; GPU, données ou clés requis. | Journal de construction, durée. |
| | C9 | Exécution sans erreur fatale | 15 | Commande exécutée avec code 0 avant le *timeout*. | Aucune commande résolue ; GPU, données ou clés requis ; *timeout* atteint (conclusion « non conclusif »). | `stdout`, `stderr`, code retour. |
| | C10 | Déterminisme (statique) et portabilité | 5 | Graines détectées (+3), pas de chemin absolu codé en dur (+2). | Langage non pris en charge. | Fichiers et lignes concernés. |
| | C11 | Stabilité observée | 5 | Deux exécutions donnent des SHA-256 identiques. | C9 non évaluable ou en échec ; aucun fichier de sortie. | Empreintes des deux exécutions. |
| | C12 | Conformité aux sorties attendues | 5 | Les sorties correspondent à celles que l'auteur déclare. | Aucune sortie attendue déclarée. | Valeurs comparées. |
| **TOTAL** | | | **100** | | | |

Cas d'états à documenter systématiquement dans le rapport : dépôt à GPU, données ou clés propriétaires, *timeout*, absence de commande, langage non pris en charge, mode hors ligne sans cache.

### 4.3. Niveau ordinal N0–N3 (règles fixées avant la campagne)

Les évaluateurs humains emploient les **mêmes définitions écrites**, ce qui rend les verdicts comparables.

| Niveau | Nom | Règle (appliquée dans cet ordre) |
| :-- | :--- | :--- |
| **N3** | Ré-exécutable et stable | C9 Vérifié **et** (C11 Vérifié **ou** C12 Vérifié). |
| **N2** | Ré-exécutable | C8 et C9 Vérifiés. |
| **N1** | Documenté, non exécuté | C5 Vérifié et au moins deux critères parmi C1, C2, C3 Vérifiés, sans que N2 soit atteint. |
| **N0** | Non exploitable | Aucune des conditions précédentes. |
| — | Non évaluable | C9 non évaluable, quelle qu'en soit la raison. Étiquette à part, **hors échelle ordinale** ; elle est comptée dans le taux de couverture et exclue du calcul du κ. |

---

## 5. Exigences non fonctionnelles et contraintes opérationnelles

* **ENF-01 — Fonctionnement hors ligne (*Offline-First*) :** pour la solution de secours sans Internet, l'outil audite des dépôts **pré-clonés** en s'appuyant sur des images Docker locales pré-cachées (plusieurs versions de Python, §3.1 Module 2) et un cache de paquets (`pip wheelhouse`). **Limite assumée :** le mode hors ligne ne fonctionne que sur les dépôts dont les dépendances ont été pré-cachées. La démonstration doit le dire.
* **ENF-02 — Sécurité et confinement :** `docker build` et `pip install` exécutent du code tiers, avec accès réseau. La phase d'installation est donc traitée comme **non fiable** : machine ou environnement dédié jetable pour la campagne (sans secrets, clés SSH ni jetons), utilisateur non-root, ressources limitées, aucun montage du socket Docker, Docker *rootless* ou machine virtuelle jetable si possible. Pendant l'exécution : `--user 1000:1000`, `--cap-drop=ALL`, `--security-opt no-new-privileges`, `--network=none`, système de fichiers racine en lecture seule.
* **ENF-03 — Performance (durées distinguées) :**
  * *Temps d'analyse* (Modules 1, 2 et 4, sans Docker) : moins de **5 secondes** sur un dépôt de taille standard.
  * *Timeout de construction* et *timeout d'exécution* : paramètres distincts, configurables, valeurs par défaut définies au gel (§7.5). Aucune borne globale n'est garantie, car l'installation de dépendances lourdes domine.
  * *Dépôt de démonstration* : choisi pour tenir en **moins de 60 secondes** de cycle complet avec cache chaud. Cet objectif vaut pour la démo, pas pour le cas général.
* **ENF-04 — Réplication par un tiers (remplace le critère 100/100) :** une personne extérieure au groupe (par exemple un groupe rapporteur) reproduit les résultats clés du chapitre **sur une machine vierge** à partir du paquet de réplication (`Dockerfile`, jeu d'essai, script unique `run_experiment.sh`). Le protocole de réplication est écrit à l'avance ; les écarts et difficultés rencontrés sont consignés et rapportés dans le chapitre. L'audit de `ReproAudit-GL` par lui-même peut figurer comme illustration (« chien mangeant sa propre nourriture »), sans objectif de score.
* **ENF-05 — Gel et versionnement :** grille, règles, prompts et outil sont figés par une étiquette Git (`grid-v1.0`, `tool-v1.0`) avant la campagne (§7.5). Tout changement ultérieur est consigné comme déviation au protocole.
* **ENF-06 — Transparence sur l'usage de l'IA :** tout usage de l'IA dans le projet (assistance au code, à la rédaction, module LLM) est journalisé et alimente la **déclaration d'usage de l'IA**, livrable noté au titre de l'intégrité.
* **ENF-07 — Contexte local :** l'outil doit fonctionner sur un poste modeste et avec une connexion limitée ou absente : cache de paquets transportable, rapports lisibles sans serveur, documentation en français. Les ressources matérielles de référence (RAM, CPU) sont documentées dans le chapitre.

---

## 6. Stack technologique retenue

| Composant | Technologie retenue | Justification technique |
| :--- | :--- | :--- |
| **Langage de l'outil** | Python 3.11+ | `ast`, `tomllib` natifs. Le dépôt audité s'exécute, lui, dans **sa propre version de Python** (image choisie par le Module 2). |
| **Interface** | CLI (`Typer` + `Rich`) et rapport HTML autonome (`Jinja2`) | Exécution rapide en ligne de commande, affichage lisible lors de la soutenance sans serveur externe. |
| **Analyse de code et dépendances** | `ast`, `nbformat`, `packaging`, `PyYAML`, `stdlib-list` | Parsing conforme à PEP 508, prise en charge des notebooks, distinction bibliothèque standard / paquets tiers. |
| **Conteneurisation** | Docker Engine + `docker` (SDK Python) | Isolation, gestion des délais et des quotas. |
| **Statistiques de l'étude** | `numpy`, `pandas`, `scikit-learn` (`cohen_kappa_score`, pondération quadratique), bootstrap maison | Calcul du κ et des intervalles de confiance dans le paquet de réplication. |
| **Module IA (optionnel)** | Client LLM interchangeable, journal JSON Lines | Comparaison de modèles et traçabilité des appels. |
| **Tests et qualité** | `pytest`, `ruff` | Validation unitaire des analyseurs et conformité du code livré. |

---

## 7. Protocole de validation : étude pilote d'évaluation (Section 6 du chapitre)

Avec 12 dépôts, l'étude ne peut pas prétendre à la généralisation. Elle est présentée comme une **étude pilote d'évaluation** (et non comme une expérience contrôlée) : elle estime l'accord de l'outil avec des évaluateurs humains, documente ses limites et donne des ordres de grandeur.

### 7.1. Questions de recherche

* **QR1 :** quel est l'accord entre le niveau N0–N3 produit par l'outil et le consensus d'évaluateurs humains, comparé à l'accord entre humains ?
* **QR2 :** avec quelle précision et quel rappel l'outil détecte-t-il les anomalies techniques (dépendances manquantes, échec d'exécution, absence de graines) ?
* **QR3 :** quel temps humain total l'outil fait-il gagner, ou perdre, par dépôt ?
* **QR4 (exploratoire) :** un LLM comme troisième évaluateur reste-t-il proche des humains sur les critères documentaires, et avec quelle stabilité ?

### 7.2. Constitution du banc d'essai

* **Corpus :** 12 dépôts de test et **4 dépôts de calibration** (jamais utilisés dans l'analyse), soit 16 dépôts tirés.
* **Critères d'inclusion :** dépôt public ; code principalement en Python (scripts ou notebooks) ; lié à un article ou mémoire de génie logiciel ; README présent ; dépôt accessible au moment du tirage. **Exclusion :** autres langages (motif consigné). Pour tester la sortie « Non évaluable », au plus 2 dépôts requérant GPU ou données propriétaires peuvent être inclus ; ils sont identifiés comme tels et comptés dans le taux de couverture.
* **Strates par provenance** (définies indépendamment de ce que mesure l'outil, pour ne pas gonfler l'accord) :
  * *S1* : artefacts d'articles ayant reçu un badge ACM dans les actes de conférences (ICSE, MSR, FSE, etc.).
  * *S2* : artefacts d'articles des mêmes conférences et années **sans badge**, avec lien vers un dépôt.
  * *S3* : dépôts associés à des mémoires de Master, notamment locaux (contexte du département).
* **Échantillonnage :** tirage **aléatoire à graine fixée** (`sample_benchmark.py`, graine publiée) dans chaque strate, à partir d'une base d'échantillonnage documentée (liste des articles et des liens). La répartition visée est de 4 dépôts de test par strate. On n'écarte ni ne sélectionne **aucun dépôt** parce qu'il serait « cassé » ou « propre » : la qualité réelle est établie *a posteriori* par les évaluateurs humains. Règle d'arrêt fixée à l'avance : si certains niveaux N0–N3 sont absents de l'échantillon, on le **signale comme limite** plutôt que de forcer le tirage.

### 7.3. Évaluateurs et mise en aveugle

* **Au moins deux évaluateurs humains extérieurs** au groupe (par exemple des membres d'un groupe rapporteur), formés à la grille sur les dépôts de calibration. Les membres du groupe conçoivent la grille et l'outil et **n'évaluent pas** le jeu de test.
* Les évaluateurs travaillent **indépendamment** et **sans voir la sortie de l'outil**. Le désaccord est d'abord rapporté tel quel, puis résolu par discussion ou par un troisième évaluateur pour former le consensus.
* Les évaluateurs appliquent la grille manuelle et les définitions N0–N3 (§4.3). Ils renseignent aussi, pour chaque critère, un jugement ayant valeur de référence pour QR2.

### 7.4. Calibration

* Les 4 dépôts de calibration servent à former les évaluateurs et à régler les règles de l'outil (motifs de README, correspondance imports→paquets).
* Ils sont **retirés** du jeu de test et de toute analyse finale.

### 7.5. Gel du protocole

Avant la campagne sur le jeu de test, on fige et on étiquette (`grid-v1.0`, `tool-v1.0`) : la grille et ses poids, les définitions N0–N3, les règles de l'outil, les *timeouts*, les prompts du module LLM et les analyses prévues. La date et les empreintes de gel sont consignées dans le paquet de réplication. Toute modification postérieure est une déviation, rapportée comme telle.

### 7.6. Métriques et analyses prévues

1. **Accord humain–humain d'abord :** κ de Cohen **pondéré (quadratique)**, car N0–N3 est ordinal, plus le pourcentage d'accord brut et la matrice de confusion. Si cet accord est faible, la grille manuelle est elle-même problématique et le chapitre le discute avant toute comparaison avec l'outil.
2. **Accord outil–consensus (QR1) :** κ pondéré avec **intervalle de confiance par bootstrap** (rééchantillonnage des dépôts, nombre de tirages fixé au gel) et matrice de confusion. Les dépôts « Non évaluable » sont exclus du κ et rapportés séparément. Avec 12 dépôts, l'intervalle sera large : il est présenté comme tel.
3. **Précision et rappel (QR2)** par type d'anomalie, **au niveau des critères**, contre le jugement de référence des évaluateurs (dépendances manquantes, échecs de construction ou d'exécution, graines absentes, chemins absolus).
4. **Efficacité (QR3) :** comparer le **temps humain total** sans outil au temps humain total **avec** l'outil (lecture du rapport, vérification des preuves, décision), et non des minutes contre des secondes. Le temps machine de l'outil est rapporté à part (clonage, construction, exécution) avec l'état du cache. La condition « avec outil » est réalisée par d'autres évaluateurs, ou par les mêmes après un délai de séparation, avec ordre contrebalancé ; le choix est fixé au gel.
5. **Évaluateur LLM (QR4, exploratoire) :** entrée = README et arborescence, sortie = critères documentaires de la grille. Trois exécutions par dépôt, paramètres figés ; κ LLM–humains, LLM–outil et **stabilité intra-LLM** entre exécutions. Journal complet (RF-09). Résultats présentés comme exploratoires.
6. **Ablation (RF-10) :** proportion de dépôts passant de « Non évaluable (aucune commande) » à évaluable avec l'inférence de commande, et exactitude des commandes proposées.

### 7.7. Analyse de sensibilité des poids

Calculer le score indicatif des 12 dépôts avec **trois jeux de poids** : (a) poids de la grille, (b) poids uniformes, (c) poids orientés exécution. Comparer les classements (corrélation de rang de Kendall) et signaler les dépôts dont le rang change fortement. Le niveau N0–N3, dérivé par règles, n'en dépend pas.

### 7.8. Menaces à la validité

| Type | Menace | Mesure prévue |
| :--- | :--- | :--- |
| **Construit** | La ré-exécutabilité n'est pas la reproductibilité ; les indicateurs de disponibilité ne sont pas un badge ACM ; les poids sont conventionnels. | Terminologie explicite (§1.3), sensibilité des poids (§7.7). |
| **Interne** | Biais de sélection, biais d'évaluateur, effet d'apprentissage, évaluateurs formés sur la grille de l'outil. | Strates par provenance et tirage à graine fixée, évaluateurs externes en aveugle, ordre contrebalancé, gel du protocole. |
| **Externe** | Python seulement, 12 dépôts, forte part de dépôts d'apprentissage automatique, dépôts à GPU hors portée. | Pilote assumé, couverture rapportée, aucune généralisation. |
| **Conclusion** | n petit, intervalles de confiance larges, κ instable. | Bootstrap, résultats descriptifs, κ humain–humain en référence. |
| **Fiabilité** | Variabilité réseau, versions de Docker ou de paquets, non-déterminisme du LLM. | Versions consignées, double exécution, trois exécutions du LLM, journal complet. |
| **Limites de l'outil** | Ne juge ni la pertinence scientifique ni les expériences à GPU ou données propriétaires. | Étiquette « Non évaluable », section « Ce que cet audit ne vérifie pas ». |

### 7.9. Éthique

On exécute le code de tiers : respecter les licences, ne rien republier de leurs dépôts au-delà de références et de résultats agrégés, et formuler les résultats comme des constats sur la **ré-exécutabilité technique** et non comme un jugement sur le travail des auteurs. Envisager d'anonymiser les dépôts dans le chapitre quand un résultat est un échec.

---

## 8. Alignement avec le workshop

Les références de sections renvoient aux documents du workshop (note de cadrage et guide d'organisation), à confirmer lors de la relecture finale.

| Exigence | Traitement dans le projet |
| :--- | :--- |
| Thème : quatre piliers + IA | Fil conducteur de la reproductibilité, volets IA, cas pratique mobilisant les quatre piliers (annexe A). |
| Production technique et paquet reproductible | `ReproAudit-GL`, paquet de réplication, réplication par un tiers (ENF-04). |
| Plan de chapitre et budget de pages (15–25 p.) | Annexe A, à faire valider après la première semaine. |
| Grille de notation du chapitre (guide §8.1) | L'étude de cas pèse peu (10/100) face aux concepts, à l'état de l'art, à l'analyse critique et au contenu méthodologique (60/100) : la rédaction démarre dès la semaine 1 (§9). |
| Intégrité et usage de l'IA (guide §2, §8.1) | Déclaration d'usage de l'IA = livrable (ENF-06). |
| Contexte africain (note §11.3) | Dépôts de mémoires locaux (strate S3), fonctionnement hors ligne, poste modeste (ENF-01, ENF-07). |
| Format oral (guide §5.1) | **20 minutes** de présentation et **5 minutes** de démonstration. Créneau de passage : **à confirmer** auprès de la coordination. |
| Peer review (guide §7, §11) | Chapitre attendu à **J-14**, transmis aux rapporteurs à **J-10**, version corrigée à **J+7** (J = jour de passage). |
| « Guide de production des chapitres scientifiques » | Mentionné dans le guide : **à demander à la coordination** (gabarit, normes de rédaction). |

### 8.1. Plan de la démonstration (5 minutes)

* Dépôt **pré-cloné et pré-caché**, choisi pour tenir en moins de 60 s.
* Déroulé : lancer l'audit, montrer le rapport (états par critère, niveau N0–N3, couverture), ouvrir une preuve (journal ou ligne d'AST), montrer un critère « Non évaluable » avec sa raison.
* Annoncer honnêtement que le mode hors ligne ne vaut que pour les dépôts pré-cachés.
* **Vidéo de secours** enregistrée à l'avance.

---

## 9. Planification de réalisation

Les durées sont comptées en jours à partir du démarrage du cycle de 14 jours, qui doit **se terminer à J-14** (remise du chapitre). Le planning inverse celui de la v1 : le fond est rédigé dès la semaine 1, le développement du MVP avance en parallèle, le protocole est gelé avant la campagne. *À recaler sur les dates réelles du guide (§7, §11).*

### 9.1. Cycle de 14 jours (jusqu'à J-14)

| Période | Jalons techniques (`ReproAudit-GL`) | Jalons de rédaction et de gouvernance | Livrables |
| :--- | :--- | :--- | :--- |
| **Jours 1 – 2** | Dépôt Git, architecture, choix des images Python à pré-cacher. | Obtenir le guide de production des chapitres ; valider le plan de chapitre et son budget de pages ; écrire la grille à trois états et l'ébauche du protocole ; recruter les évaluateurs externes ; ouvrir le journal d'usage de l'IA. | Plan de chapitre validé, grille v0.9, protocole v0.9. |
| **Jours 3 – 5** | **Modules 1 et 2** (AST, notebooks, README, dépendances, version Python). | Rédiger fondements, méthodes expérimentales, software analytics, DSR. Constituer la base d'échantillonnage et tirer les 16 dépôts à graine fixée. | Tests `pytest` des analyseurs, base d'échantillonnage publiée, brouillons de sections. |
| **Jours 5 – 7** | **Module 3** (installation confinée, double exécution, hors ligne) et **Module 4** (états, niveaux, rapports). | Rédiger reproductibilité et IA (trois volets). Former les évaluateurs sur les dépôts de calibration. | Prototype v0.1, évaluateurs formés. |
| **Jour 8** | Module 5 minimal (journal LLM). **Gel :** étiquettes `grid-v1.0` et `tool-v1.0`. | Valider le protocole gelé (empreintes, date). | Protocole gelé et daté. |
| **Jours 8 – 10** | Campagne : audit automatisé, trois exécutions du LLM. | Évaluation humaine en aveugle, en parallèle ; consensus. | Données brutes de l'étude. |
| **Jours 10 – 12** | Analyses (κ, bootstrap, précision/rappel, temps, sensibilité) ; paquet de réplication ; envoi à un tiers pour réplication (ENF-04). | Rédiger le cas pratique et la discussion critique ; compléter les menaces à la validité. | Chapitre quasi complet, paquet de réplication. |
| **Jours 13 – 14** | Corrections techniques mineures (tout changement après gel est une déviation). | Relire, vérifier **chaque référence** (note §4.5), rédiger la déclaration d'usage de l'IA, finaliser le chapitre. | Chapitre (`INF4027_Groupe15_ReproAudit_V1.docx`), déclaration IA, archive reproductible, **remise à J-14**. |

### 9.2. Après la remise

| Période | Actions | Livrables |
| :--- | :--- | :--- |
| **J-14 → J-10** | Intégrer le retour de la réplication par le tiers ; corriger le paquet ; transmission du chapitre aux rapporteurs à **J-10**. | Rapport de réplication. |
| **J-10 → J** | Diapositives pour 20 min d'exposé ; démo de 5 min en mode **100 % hors ligne** ; vidéo de secours ; répétitions chronométrées ; préparer les réponses aux commentaires des rapporteurs. | Support finalisé, environnement de démo prêt. |
| **J** | Présentation orale et démonstration. | — |
| **J+7** | Version corrigée du chapitre, avec réponse aux rapporteurs. | `INF4027_Groupe15_ReproAudit_V2.docx`. |

### 9.3. Risques principaux

| Risque | Parade |
| :--- | :--- |
| Les évaluateurs externes ne sont pas disponibles. | Les contacter dès les jours 1 à 2 ; prévoir un tiers de repli ; réduire le jeu de test plutôt que d'utiliser des évaluateurs internes. |
| Trop peu de dépôts exécutables dans l'échantillon. | Règle d'arrêt (§7.2) : signaler la limite, ne pas forcer le tirage. |
| Dépassement de temps sur la campagne. | *Timeouts* fixés au gel ; dépôts hors délai classés « Non évaluable (timeout) ». |
| Retard de rédaction. | Rédaction dès la semaine 1 ; budget de pages (annexe A). |
| Démonstration défaillante. | Dépôt pré-caché, vidéo de secours. |

---

## Annexe A. Plan de chapitre et mapping avec le projet

Budget indicatif pour **23 pages** (références hors décompte, à valider avec le guide de production).

| Section | Pages | Contenu |
| :--- | :-: | :--- |
| 1. Introduction | 1 | Problème, base de reproductibilité (voir ci-dessous), question et plan. |
| 2. Fondements de la recherche en génie logiciel | 2 | Paradigmes, validité, reproductibilité (terminologie ACM 2020). |
| 3. Méthodes expérimentales | 3 | Expériences et études d'évaluation, validité, protocole (lien §7). |
| 4. Software analytics | 3 | Analyse de dépôts, mesures, pièges (lien Modules 1–2). |
| 5. Design Science Research | 3 | Processus de Peffers, standard « Engineering Research ». |
| 6. Reproductibilité des artefacts | 3 | Badges, ré-exécutabilité, partage d'artefacts (fil conducteur). |
| 7. IA et recherche en génie logiciel | 4 | **Outil du chercheur** (revue de littérature, annotation, analyse) ; **objet d'étude** (non-déterminisme, modèles fermés, contamination) ; **pratiques et lignes directrices**. |
| 8. Cas pratique : `ReproAudit-GL` | 3 | Conception DSR, étude pilote, résultats, menaces. |
| 9. Discussion et conclusion | 1 | Limites, perspectives. |

**Cas pratique et quatre piliers :** DSR pour la conception ; comparaison outil / humains pour l'expérimental ; analyse statique de dépôts pour l'analytics ; reproductibilité comme objet étudié ; IA via le module LLM.

**Base pour l'étape « problème » du DSR :** une étude publiée à ICSE '26 sur des articles centrés sur les LLM a trouvé seulement 5 études exécutables sur 18, aucune n'étant entièrement reproduite (Angermeir et al.). *Chiffres à re-vérifier dans l'article avant citation.*

---

## Annexe B. Traçabilité exigences ↔ critères ↔ modules

| Exigence | Critères de la grille | Module |
| :--- | :--- | :--- |
| RF-01 | — | 1 |
| RF-02 | C1, C2, C3 | 1 |
| RF-03 | C10 | 1 |
| RF-04 | C5, C6, C7 | 2 |
| RF-05 | C8, C9 | 3a, 3b |
| RF-06 | C11, C12 | 3b |
| RF-07 | Tous, niveau N0–N3, score indicatif | 4 |
| RF-08 | C4 | 1 |
| RF-09 | (hors score) | 5 |
| RF-10 | (hors score) | 5 |

---

## Annexe C. Lectures et références

Les liens `utm_source=chatgpt.com` de la v1 sont supprimés. **Chaque référence doit être vérifiée sur sa source primaire avant d'entrer dans le chapitre** (note §4.5).

| Référence | Statut |
| :--- | :--- |
| ACM, *Artifact Review and Badging* — politique publiée sur acm.org (et non sur la page d'une conférence) | À vérifier sur acm.org |
| Peffers, Tuunanen, Rothenberger & Chatterjee, *A Design Science Research Methodology for Information Systems Research*, JMIS | De mémoire — à vérifier |
| Hevner, March, Park & Ram, « Design Science in Information Systems Research », MIS Quarterly, 2004 | De mémoire — à vérifier |
| Wohlin et al., *Experimentation in Software Engineering* | De mémoire — à vérifier |
| Ralph et al., *Empirical Standards for Software Engineering Research*, arXiv:2010.03525 | Vérifiée lors de la revue |
| Menzies & Zimmermann, « Software Analytics: So What? », IEEE Software 30(4), 31–37 (2013) | Vérifiée lors de la revue |
| Baltes et al., *Guidelines for Empirical Studies in Software Engineering involving Large Language Models*, arXiv:2508.15503 | Vérifiée lors de la revue |
| Sallou, Durieux & Panichella, *Breaking the Silence: the Threats of Using LLMs in Software Engineering*, arXiv:2312.08055 | Vérifiée lors de la revue |
| Ahmed, Devanbu, Treude & Pradel, *Can LLMs Replace Manual Annotation of Software Engineering Artifacts?*, MSR 2025 | Vérifiée lors de la revue |
| Angermeir et al., *Reflections on the Reproducibility of Commercial LLM Performance in Empirical Software Engineering Studies*, ICSE '26 | Vérifiée lors de la revue |
| Timperley et al., étude sur le partage d'artefacts, arXiv:2008.01046 | Titre à compléter |
| Winter et al., rétrospective sur dix ans d'évaluation d'artefacts, ESEC/FSE '22 | Titre à compléter |
