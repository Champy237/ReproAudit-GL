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

Chaque critère reçoit l'état `verified`, `failed` ou `not_evaluable`, avec une preuve. Le niveau N0–N3 et le score indicatif doivent être accompagnés de la couverture ; le score ne remplace pas le détail des critères.

Version et archive : ReproAudit-GL `0.1.1`, DOI de version [10.5281/zenodo.24742942](https://doi.org/10.5281/zenodo.24742942). Le DOI conceptuel [10.5281/zenodo.24741330](https://doi.org/10.5281/zenodo.24741330) regroupe les versions.

## 3. Deux cas complémentaires

### 3.1 Dépôt contrôlé : `examples/demo_repo`

Ce petit artefact fourni avec le projet vérifie un comportement déterministe : le programme écrit `results/out.txt` avec le contenu `ok`. Dans le conteneur, le répertoire `results/` est monté comme volume de sortie et l’outil enregistre le fichier sous `out.txt` dans les preuves. La sortie et son SHA-256 attendu sont déclarés dans `examples/demo_repo/reproaudit.yml`. Ce dépôt sert à vérifier le comportement attendu du pipeline, mais ne représente pas la diversité des dépôts de recherche.

Exécuter l’audit complet sans `--skip-sandbox`, vers un dossier de sortie neuf :

```bash
reproaudit audit ./examples/demo_repo -o ./audit_output_demo_complet
```

Conserver le build (`build_ok` et `build_log`), les deux codes de sortie (`run1_exit`, `run2_exit`), les empreintes (`run1_hashes`, `run2_hashes`), leur comparaison, la vérification des sorties attendues et les rapports JSON/Markdown/HTML. Le SHA-256 attendu pour `out.txt` est `dc51b8c96c2d745df3bd5590d990230a482fd247123599548e0632fdbf97fc22` ; le rapport final doit toutefois citer les valeurs effectivement observées.

Le rapport joint `audit_output/audit_report.md` est un ancien audit de `tests/fixtures/sample_repo` en mode `skip-sandbox` (outil 0.1.0, 65/100 sur 65 %). **Ce n’est pas le résultat de la démo contrôlée** et il ne doit pas être cité comme tel.

### 3.2 Dépôt réel : JUS_FRUITS

Présenter JUS_FRUITS comme un cas réel complémentaire pour discuter les limites des heuristiques et les faux positifs/faux négatifs, pas comme un dépôt contrôlé ni une vérité terrain. Renseigner le chemin réellement audité, le commit, la date, le mode Docker, le rapport et les preuves. En particulier, tout signalement C7 doit être confronté aux imports et aux fichiers de dépendances avant d’être interprété.

Le rapport et les résultats de JUS_FRUITS restent à compléter à partir d’une exécution réelle. Ne pas inventer de verdict, de score ou de faux positif.

## 4. Protocole de la démonstration

### Environnement à consigner

Compléter avec les valeurs de la machine utilisée lors de l'audit final :

| Élément | Valeur observée |
|---------|-----------------|
| Système d'exploitation | Ubuntu 24.04.5 LTS |
| Version Python locale | [à compléter avec `python --version`] |
| Version Docker | 29.1.3 |
| Image de base | `python:3.11-slim` |
| Version ReproAudit-GL | `0.1.1` |
| Version de grille | `grid-v0.9` |
| Commit ou tag audité | [à relever dans le rapport / le dépôt] |
| Date et heure | [à compléter] |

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

Discuter ce que chaque cas permet réellement de conclure : pour la démo, comportement contrôlé et sortie attendue ; pour JUS_FRUITS, limites et alertes vérifiées par un humain. Ne pas généraliser à partir de ces deux cas.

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

Conclure sur la contribution et la portée réelles : ReproAudit-GL structure et accélère une partie de l'inspection technique, en rendant les preuves et les limites visibles. Il assiste le jugement humain ; il ne s'y substitue pas.
