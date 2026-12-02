# Contenu à intégrer au rapport final — cas pratique ReproAudit-GL

Ce canevas peut être adapté dans le chapitre final. Les éléments entre crochets sont à compléter avec les preuves de la dernière exécution Docker complète. Ne pas remplacer des résultats manquants par des résultats simulés ou attendus.

## 1. Problème et objectif

Les dépôts de recherche disponibles en ligne ne sont pas nécessairement faciles à ré-exécuter : instructions incomplètes, environnement mal spécifié, dépendances non déclarées ou sorties instables. Le cas pratique ReproAudit-GL vise à assister un évaluateur humain en collectant des preuves techniques sur un dépôt Python et en produisant un rapport explicable.

L'outil évalue la **ré-exécutabilité technique**. Il ne valide ni la méthode scientifique ni la véracité des résultats d'un article, et n'attribue pas de badge ACM.

## 2. Description de l'artefact

ReproAudit-GL est un outil Python en ligne de commande. Pour la version publiée `0.1.1`, il enchaîne :

1. une analyse statique et documentaire ;
2. une analyse de l'environnement et des dépendances ;
3. une construction Docker et, si elle aboutit, deux exécutions du projet ;
4. un scoring selon la grille implémentée `grid-v0.9` et la génération de rapports JSON, Markdown et HTML.

Le modèle d'évaluation comporte 12 critères (C1–C12). Chaque résultat associe un état (`verified`, `failed` ou `not_evaluable`), des points, une preuve et, si nécessaire, une raison. Le rapport global présente le niveau, le score indicatif, la couverture et les limites. `not_evaluable` est distinct d'un échec ; un score n'est donc interprétable qu'avec sa couverture et les critères non évalués.

Le modèle conceptuel qui formalise les preuves, les états, le calcul du score et de la couverture ainsi que les règles N0–N3 est présenté dans [MODELE_EVALUATION_REPROAUDIT.md](./MODELE_EVALUATION_REPROAUDIT.md).

Le classement complet des productions techniques demandées (étude de cas, prototype, diagramme, modèle et démonstration), avec leur état d’avancement, est dans [PRODUCTION_TECHNIQUE.md](./PRODUCTION_TECHNIQUE.md).

### Schéma fonctionnel

![Schéma fonctionnel de ReproAudit-GL](./diagramme_architecture_reproaudit.svg)

Le fichier SVG est vectoriel et peut être inséré directement comme figure dans le rapport final.

Version et archive : ReproAudit-GL `0.1.1`, DOI de version [10.5281/zenodo.24742942](https://doi.org/10.5281/zenodo.24742942). Le DOI conceptuel [10.5281/zenodo.24741330](https://doi.org/10.5281/zenodo.24741330) regroupe les versions.

## 3. Dépôt contrôlé et essai technique supplémentaire

### 3.1 Dépôt contrôlé : `examples/demo_repo`

Ce petit artefact fourni avec le projet vérifie un comportement déterministe : le programme écrit `results/out.txt` avec le contenu `ok`. Dans le conteneur, le répertoire `results/` est monté comme volume de sortie et l’outil enregistre le fichier sous `out.txt` dans les preuves. La sortie et son SHA-256 attendu sont déclarés dans `examples/demo_repo/reproaudit.yml`. Ce dépôt sert à vérifier le comportement attendu du pipeline, mais ne représente pas la diversité des dépôts de recherche.

Exécuter l’audit complet sans `--skip-sandbox`, vers un dossier de sortie neuf :

```bash
reproaudit audit ./examples/demo_repo -o ./audit_output_demo_complet
```

Conserver le build (`build_ok` et `build_log`), les deux codes de sortie (`run1_exit`, `run2_exit`), les empreintes (`run1_hashes`, `run2_hashes`), leur comparaison, la vérification des sorties attendues et les rapports JSON/Markdown/HTML. Le SHA-256 attendu pour `out.txt` est `dc51b8c96c2d745df3bd5590d990230a482fd247123599548e0632fdbf97fc22` ; le rapport final doit toutefois citer les valeurs effectivement observées.

Le rapport `audit_output_demo/audit_report.md` est un ancien audit en mode `skip-sandbox` (outil 0.1.0) et détectait un DOI synthétique dans l'ancienne version de la démo. Il ne représente ni l'état actuel du dépôt, ni un audit Docker complet. L'ancien `audit_output/audit_report.md` concerne quant à lui `tests/fixtures/sample_repo`. Aucun de ces rapports ne doit être cité comme résultat final de la démo.

### 3.2 Essai technique supplémentaire : `pypa/sampleproject`

Un audit complémentaire a été réalisé sur `https://github.com/pypa/sampleproject` afin d'observer le traitement d'une cible distante. Cet essai exploratoire est distinct de la démonstration contrôlée `examples/demo_repo` et ne la remplace pas. Ses résultats et ses limites sont détaillés à la section 5.2.

## 4. Protocole de la démonstration

### Environnement observé pour l'essai GitHub

| Élément | Valeur observée |
|---------|-----------------|
| Système d'exploitation | Ubuntu 24.04.5 LTS |
| Version Python locale (`.venv`) | 3.12.3 |
| Version Docker | 29.1.3 |
| Image de base de la cible | `python:3.9-slim` |
| Version ReproAudit-GL | `0.1.1` |
| Version de grille | `grid-v0.9` |
| Cible et commit audité | `pypa/sampleproject` — `621e4974ca25ce531773def586ba3ed8e736b3fc` |
| Date du rapport | `2026-12-02T12:20:58Z` |
| Mode | `online` |

Ces valeurs décrivent l'essai GitHub seulement. Pour `examples/demo_repo` et JUS_FRUITS, consigner séparément l'image, le commit et l'horodatage tirés de leurs propres rapports.

### Commande et conservation des preuves

La démonstration complète est réalisée sans `--skip-sandbox` :

```bash
reproaudit audit ./examples/demo_repo -o ./audit_output_demo_complet
```

Conserver avec le rapport final les rapports produits et les fichiers `static_evidence.json`, `dependency_evidence.json` et `sandbox_evidence.json`. Noter également la commande exacte, les codes de sortie des deux exécutions, les empreintes, les éventuels timeouts et l’état du cache Docker. Le dossier de sortie doit correspondre à cette exécution, pas à un ancien audit.

Un premier essai a été bloqué par les permissions sur `/var/run/docker.sock` : l'outil n'a pas pu accéder au serveur Docker. L'utilisateur a été ajouté au groupe `docker`, puis l'accès a été activé dans le terminal avec `newgrp docker`. `docker info` a ensuite affiché les informations du serveur. Cette difficulté opérationnelle est résolue, mais le test Docker complet doit encore être relancé avant de renseigner les résultats finaux.

## 5. Résultats effectivement observés à ce jour

### Premier audit, incomplet

Le premier audit du dépôt de démonstration a produit un niveau `not_evaluable`, un score indicatif de **89/100 sur 45 % de couverture**. C8 à C9 et C11 à C12 n'ont pas pu être évalués, car le processus d'audit n'avait pas accès au socket Docker. Ce score décrit donc uniquement le périmètre évalué lors de cet essai ; **il ne doit pas être présenté comme le résultat de l'audit Docker complet**.

Parmi les résultats statiques affichés, C1, C2, C3, C5 et C10 étaient vérifiés ; C4 était en échec, et C6–C7 non évaluables. C4 est cohérent avec le périmètre : la démo n'a pas d'archive autonome, même si le projet parent est archivé sur Zenodo.

### Essai Docker d'une cible GitHub — `pypa/sampleproject`

Cet essai complémentaire a été exécuté en mode `online`, sans `--skip-sandbox`. Il permet d'observer le build et l'exécution d'une cible distante, mais ne constitue pas un résultat sur JUS_FRUITS ni sur la démo contrôlée.

| Élément | Résultat observé |
|---------|------------------|
| Cible / commit | `https://github.com/pypa/sampleproject` / `621e4974ca25ce531773def586ba3ed8e736b3fc` |
| Date du rapport | `2026-12-02T12:20:58Z` |
| Build Docker (C8) | Réussi, image `python:3.9-slim` |
| Commande résolue | `pytest -q` |
| Exécution 1 / 2 (C9) | Code `127` / code `127` |
| Journaux | `pytest: not found` dans les deux exécutions |
| Empreintes (C11) | `run1_hashes={}`, `run2_hashes={}`, `hashes_match=null` |
| Sorties attendues (C12) | Non déclarées ; `expected_outputs_match=null` |
| Niveau / score / couverture | `N0` / `39/100` / `90 %` |

Le vecteur d'états est : C1 `failed`, C2 `verified`, C3 `failed`, C4 `failed`, C5 `verified`, C6 `failed`, C7 `failed`, C8 `verified`, C9 `failed`, C10 `failed`, C11 `not_evaluable`, C12 `not_evaluable`. C11 et C12 ne sont pas des échecs de comparaison : aucune sortie n'a été produite et aucune sortie attendue n'était déclarée. Le build ayant réussi, le code `127` signale ici que la commande `pytest` n'était pas disponible dans l'image, pas une erreur d'accès au serveur Docker.

Les signalements C4, C6 et C7 sont ceux de l'analyse automatique. Le signalement de `nox` et l'absence de métadonnée d'archivage détectée doivent être vérifiés manuellement avant de conclure à un faux positif ou à l'absence réelle d'archive. Les preuves sont dans `audit_output_github_complet/audit_report.md` et `audit_output_github_complet/sandbox_evidence.json`.

### Audit Docker complet du dépôt contrôlé — à compléter

Ne remplir cette table qu'après avoir relancé la commande une fois `docker info` fonctionnel. Reprendre les valeurs du rapport et de `sandbox_evidence.json`.

| Élément à rapporter | Résultat observé |
|---------------------|------------------|
| Build Docker (C8) | [état, durée, motif ou preuve] |
| Exécution 1 (C9) | [code de sortie observé, durée] |
| Exécution 2 | [code de sortie observé, durée] |
| Sorties et empreintes (C11) | [fichiers, SHA-256 par exécution, comparaison] |
| Sortie attendue (C12) | [conforme / non conforme / non évaluable, preuve] |
| Niveau final | [N0–N3 ou `not_evaluable`] |
| Score indicatif | [score] |
| Couverture | [pourcentage, dénominateur et critères non évaluables] |

Présenter le vecteur complet C1–C12 avec l’état, les points et une preuve lisible pour chaque critère. Rapporter le score **avec** la couverture et la liste des critères non évalués : par exemple, « 100/100 sur 45 % » n’équivaut pas à « 100/100 sur 100 % ». Expliquer les critères non évaluables. Ne pas valider C4 pour le sous-dépôt de démo à partir du DOI de l'archive du projet parent.

### Audit de JUS_FRUITS — à compléter sur preuves

| Élément | Résultat observé |
|---------|------------------|
| Chemin / URL et commit | [à compléter] |
| Date, version de l’outil et mode Docker | [à compléter] |
| Vecteur C1–C12, score et couverture | [à compléter] |
| Critères non évaluables | [à compléter avec raisons] |
| Signalements à vérifier (notamment C7) | [à compléter avec preuves] |
| Décision humaine / limites | [à compléter, sans extrapolation] |

## 6. Adjudication des divergences

Compléter une ligne par dépôt × critère (ou par import pour C7), à partir des deux évaluations indépendantes et de leur consensus. `TP` = alerte confirmée ; `FP` = alerte non confirmée ; `FN` = anomalie manquée ; `TN` = absence correctement reconnue ; `NE` = non évaluable, jamais assimilé à une absence d’anomalie.

| Dépôt / commit | Critère / anomalie | Détection de l’outil | Verdict humain A | Verdict humain B | Consensus | TP/FP/FN/TN/NE | Preuve (fichier/ligne/config) | Décision et justification |
|---|---|---|---|---|---|---|---|---|
| [à compléter] | [ex. C7 / import] | [signalement exact ou absence] | [verdict] | [verdict] | [verdict] | [à compléter] | [preuve vérifiable] | [décision et motif] |

Pour C7, examiner si le module est standard ou local, optionnel, utilisé seulement dans les tests, importé conditionnellement, ou s’il porte un nom différent de celui du paquet déclaré. Une divergence non résolue doit rester explicitement indécidable.

## 7. Interprétation, limites et étude pilote

Discuter séparément les trois éléments : la démo contrôlée sert à vérifier un comportement attendu ; l'essai `pypa/sampleproject` montre qu'un build Docker réussi ne garantit pas que la commande détectée soit disponible ; JUS_FRUITS servira à discuter les alertes et limites sur le dépôt réel retenu. L'essai GitHub supplémentaire n'est pas une vérité terrain et ne doit pas être inclus dans le jeu pilote sans modification explicite du protocole.

L’étude humaine reste un **pilote** : 12 dépôts de test, plus 4 dépôts de calibration exclus des analyses principales. La question principale porte sur l’accord du niveau N0–N3 entre l’outil et le consensus humain. Les analyses de détection par critère, du temps et toute analyse LLM sont exploratoires. Avec n=12, le κ et les conclusions sont incertains ; rapporter les effectifs, l’accord brut, la matrice de confusion et les intervalles, sans prétendre à une généralisation.

Mentionner au minimum les limites suivantes :

- le dépôt de démonstration est petit et contrôlé ; il ne représente pas la diversité des artefacts publiés ;
- la grille et ses poids sont des choix de conception ; la version actuellement publiée utilise `grid-v0.9` ;
- l'analyse statique par heuristiques peut produire des faux positifs ou des faux négatifs ;
- deux exécutions identiques ne prouvent pas la validité scientifique ni la reproductibilité complète ;
- GPU, données privées, secrets et dépendances externes peuvent rendre certains critères non évaluables ;
- la construction d'images et l'installation de dépendances peuvent dépendre du réseau ; l'exécution de code tiers doit se faire dans un environnement contrôlé.

Si l'étude pilote avec évaluateurs humains n'a pas encore été menée, la décrire comme **protocole prévu** et ne pas publier de κ, précision/rappel ou gain de temps fictifs. Si elle a été menée, rapporter les effectifs réels, la procédure, les données agrégées, les métriques et leurs incertitudes.

## 8. Conclusion du cas pratique

À ce stade, le test distant de `pypa/sampleproject` a confirmé que ReproAudit-GL pouvait construire l'image, mais la commande résolue `pytest -q` a échoué deux fois faute d'être installée. Ce résultat illustre l'intérêt de distinguer build, exécution et stabilité, et de rapporter les preuves avec la couverture. Il ne démontre pas à lui seul la qualité générale de l'outil. L'audit Docker complet du dépôt contrôlé, l'audit JUS_FRUITS et le pilote humain restent à réaliser. ReproAudit-GL structure l'inspection technique et assiste le jugement humain ; il ne s'y substitue pas.
