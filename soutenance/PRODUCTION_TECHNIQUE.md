# Production technique de ReproAudit-GL

Ce document classe les livrables du projet selon les cinq éléments demandés : expérimentation ou étude de cas, prototype, diagramme, modèle et démonstration. Il distingue les éléments déjà produits des activités qui restent à réaliser. Aucun résultat expérimental manquant n’est estimé ou remplacé par un résultat simulé.

## Synthèse

| Élément demandé | Livrable du projet | État |
|---|---|---|
| Expérimentation / étude de cas | Audit réel de `pypa/sampleproject`, dépôt contrôlé `examples/demo_repo` et étude prévue de JUS_FRUITS | **Partiel** : l’audit GitHub est fait ; l’audit Docker contrôlé et JUS_FRUITS restent à réaliser |
| Prototype | CLI ReproAudit-GL et interface web locale | **Produit** : tests et lint passent ; l’accès Docker local reste à valider pour la démo complète |
| Diagramme | Schéma d’architecture fonctionnelle en SVG | **Produit** |
| Modèle | Modèle conceptuel d’évaluation C1–C12 et niveaux N0–N3 | **Produit**, aligné sur l’implémentation `grid-v0.9` |
| Démonstration | Scénario de présentation et script oral du cas pratique | **Préparée, à exécuter** : la démo Docker du dépôt contrôlé n’a pas encore été validée ici |

## 1. Expérimentation ou étude de cas

Cette production comprend les essais effectivement réalisés et les cas prévus pour discuter le comportement de l’outil. Un dépôt contrôlé permet de vérifier un résultat attendu ; un dépôt externe permet d’observer les limites des heuristiques sur un cas réel.

### Essai réalisé : `pypa/sampleproject`

Un audit complet en mode `online` a été exécuté sur le dépôt GitHub. Le build Docker a réussi, mais la commande résolue `pytest -q` a échoué deux fois avec le code `127` (`pytest: not found`). Le rapport indique **N0**, **39/100 sur 90 % de couverture** ; C11 et C12 sont non évaluables. Ces résultats décrivent cet essai seulement, et ne constituent pas une vérité terrain.

- [Rapport d’audit](../audit_output_github_complet/audit_report.md)
- [Preuves de sandbox](../audit_output_github_complet/sandbox_evidence.json)

### Cas contrôlé : `examples/demo_repo`

Le dépôt contrôlé est préparé pour exécuter `python main.py` et produire `out.txt`, avec une empreinte attendue déclarée dans sa configuration. Il correspond au cas complémentaire recommandé pour tester le comportement attendu du pipeline.

**À faire avant de présenter un résultat complet :** exécuter l’audit sans `--skip-sandbox`, puis consigner les vraies valeurs de build, codes de sortie, empreintes, critères, score et couverture. Le dernier essai web dans cet environnement a signalé un refus d’accès au socket Docker ; il ne valide donc pas l’exécution du dépôt contrôlé.

- [Dépôt de démonstration](../examples/demo_repo/)
- [Configuration et sortie attendue](../examples/demo_repo/reproaudit.yml)
- [Script oral et commandes de démonstration](./SPEECH_cas_pratique.md)

### Cas réel complémentaire : JUS_FRUITS

L’audit de JUS_FRUITS reste à effectuer. Il servira à discuter les faux positifs et faux négatifs, notamment les imports signalés par C7, après vérification humaine des fichiers concernés. **Ne pas renseigner de score, de verdict ou de conclusion avant d’avoir le rapport et les preuves de l’audit réel.**

### Étude pilote avec évaluateurs

Le protocole d’évaluation indépendante et de calibration est décrit dans [PHASE5_protocole_evaluation.md](../conception/PHASE5_protocole_evaluation.md). Tant que les évaluations humaines ne sont pas réalisées, les accords, κ, précisions, rappels et temps d’analyse sont des résultats **à mesurer**, pas des résultats acquis.

## 2. Prototype

Le prototype est l’outil exécutable ReproAudit-GL :

- **CLI** : commande `reproaudit audit <cible>` pour auditer un dossier, une archive ZIP ou une URL Git ;
- **interface web locale** : commande `reproaudit web`, accessible sur `http://127.0.0.1:8765` ;
- **résultats** : preuves statiques, dépendances, sandbox si disponible, scoring et rapports JSON, Markdown et HTML.

L’interface web est un prototype mono-utilisateur, lié à l’interface locale, et non un service à exposer sur Internet. La suite actuelle compte **39 tests passés** et le lint Ruff est propre. Cela vérifie le logiciel, mais ne remplace pas l’essai Docker complet sur le dépôt contrôlé.

- [README et guide de lancement](../README.md)
- [Code de l’interface web](../reproaudit/web_app.py)
- [Page du prototype](../reproaudit/templates/web_app.html)
- [Tests du prototype web](../tests/test_web_app.py)

## 3. Diagramme

Le diagramme présente les entrées, les modules M1–M4, les preuves et rapports produits, ainsi que le traitement des critères non évaluables.

- [Diagramme d’architecture fonctionnelle (SVG)](./diagramme_architecture_reproaudit.svg)

## 4. Modèle

Le modèle formalise la transformation des preuves en états C1–C12, puis en niveau ordinal, score indicatif et couverture. Il précise également que `not_evaluable` ne signifie pas « échec » et que le score doit être lu avec la couverture et le vecteur complet.

- [Modèle conceptuel d’évaluation ReproAudit-GL](./MODELE_EVALUATION_REPROAUDIT.md)
- [Grille de conception détaillée](../conception/PHASE4_grille_evaluation.md)

## 5. Démonstration

Le scénario principal est une démonstration **live** du dépôt contrôlé, avec sandbox Docker activée :

```bash
docker info
reproaudit audit ./examples/demo_repo -o ./audit_output_demo_complet
```

Pendant la démo, montrer :

1. le build et la commande résolue ;
2. les deux codes de sortie et les empreintes dans `sandbox_evidence.json` ;
3. le rapport avec le vecteur C1–C12, la couverture et les critères non évalués ;
4. la distinction entre la démo contrôlée et le dépôt réel discuté.

Le détail du scénario et du discours est dans [SPEECH_cas_pratique.md](./SPEECH_cas_pratique.md). Si Docker échoue le jour de la présentation, une vidéo peut servir de repli uniquement si elle correspond à une exécution réelle et est annoncée clairement comme **exécution enregistrée**. Une analyse avec `--skip-sandbox` ne doit pas être présentée comme une démonstration Docker complète.

## Éléments à finaliser avant la remise

- [ ] Relancer l’audit complet de `examples/demo_repo` avec Docker et archiver les preuves de cette exécution.
- [ ] Auditer JUS_FRUITS et vérifier humainement les alertes, en particulier C7.
- [ ] Réaliser le pilote humain avant de publier des métriques d’accord ou de performance.
- [ ] Répéter la démonstration sur la machine de soutenance et préparer, si nécessaire, une vidéo d’exécution réelle.
- [ ] Compléter la [liste des membres du groupe](./LISTE_MEMBRES_GROUPE.md) séparément des livrables techniques.
