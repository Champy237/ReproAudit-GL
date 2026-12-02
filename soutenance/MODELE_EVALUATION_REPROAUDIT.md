# Modèle conceptuel d’évaluation de ReproAudit-GL

**Version de l’outil :** 0.1.1  
**Grille implémentée :** `grid-v0.9`  
**Périmètre :** ré-exécutabilité technique des dépôts Python, avec décision humaine finale.

## 1. Finalité du modèle

Ce modèle formalise la manière dont ReproAudit-GL transforme les preuves collectées dans un dépôt en résultats d’audit explicables. Il ne modélise ni la validité scientifique des résultats ni l’attribution d’un badge de reproductibilité.

L’audit est représenté par la fonction :

```text
Audit(cible, options) → rapport
```

Le rapport est construit à partir de preuves, et non d’un score calculé directement à partir du dépôt :

```text
cible
  → preuves statiques et documentaires
  → preuves de dépendances et d’environnement
  → preuves d’exécution (si la sandbox est disponible et activée)
  → états et points C1–C12
  → niveau ordinal, score indicatif et couverture
  → rapport avec preuves et limites
```

## 2. Variables du modèle

Pour chaque critère \(C_i\), le résultat est le tuple :

```text
C_i = (id_i, poids_i, état_i, points_i, preuve_i, raison_i)
```

où :

- `id_i` est l’identifiant du critère (`C1` à `C12`) ;
- `poids_i` est son poids maximal ;
- `état_i` appartient à `{verified, failed, not_evaluable}` ;
- `points_i` représente les points attribués, plafonnés au poids ;
- `preuve_i` décrit l’observation qui justifie le résultat ;
- `raison_i` précise notamment pourquoi un critère n’a pas pu être évalué.

Les preuves proviennent de trois familles :

| Famille | Exemples de preuves | Critères principalement concernés |
|---|---|---|
| Statique et documentaire | README, licence, structure, graines, chemins, archivage | C1–C4, C10 |
| Dépendances et environnement | manifestes, versions, imports, image Python | C5–C7 |
| Exécution isolée | build, codes de sortie, journaux, empreintes, sorties attendues | C8, C9, C11, C12 |

Le Module 4 transforme ces preuves en critères. Il est le seul module qui décide des états, du niveau et du score.

## 3. Grille des critères et des poids

| Catégorie | Critères | Poids total | Dimension observée |
|---|---|---:|---|
| Disponibilité et documentation | C1–C4 | 30 | Documentation, licence, organisation et archivage |
| Environnement et dépendances | C5–C7 | 30 | Déclaration de l’environnement, versions et imports |
| Exécutabilité et stabilité | C8–C12 | 40 | Construction, exécution, déterminisme observé et sorties |
| **Total** | **C1–C12** | **100** | |

Chaque critère possède une règle et une preuve attendue. Certains critères autorisent une attribution partielle de points, même si leur état final est `failed` (par exemple C1, C3, C5, C6 et C10).

## 4. États et traitement des critères non évaluables

| État | Interprétation | Traitement |
|---|---|---|
| `verified` | La preuve satisfait la règle évaluée. | Les points calculés sont pris en compte. |
| `failed` | La règle est applicable, mais n’est pas satisfaite. | Les points calculés sont pris en compte ; ils peuvent être partiels selon le critère. |
| `not_evaluable` | Les éléments disponibles ne permettent pas de conclure honnêtement. | Le poids est exclu du dénominateur du score. |

Un critère non évaluable n’est donc ni une réussite ni un échec. Par exemple, `--skip-sandbox`, l’absence de Docker, un besoin GPU ou l’absence de sortie attendue peuvent empêcher l’évaluation de certains critères dynamiques.

## 5. Score indicatif et couverture

Soit \(E\) l’ensemble des critères dont l’état n’est pas `not_evaluable`, \(w_i\) le poids et \(p_i\) les points attribués :

```text
D = Σ poids_i, pour i ∈ E
P = Σ points_i, pour i ∈ E

couverture = D / 100
score indicatif = 100 × P / D, si D > 0
```

Si aucun poids n’est évaluable (\(D=0\)), le score n’est pas disponible. La couverture reste égale à 0.

Le score est toujours présenté avec la couverture et le vecteur d’états C1–C12. Ainsi, un score élevé sur une faible couverture ne représente pas une évaluation complète. Le score est un indicateur secondaire ; il ne remplace ni les preuves ni la décision humaine.

## 6. Niveau ordinal N0–N3

Le niveau est dérivé des états des critères selon les règles suivantes, dans cet ordre :

```text
si C9 = not_evaluable :
    niveau = not_evaluable (hors échelle)
sinon si C9 = verified et (C11 = verified ou C12 = verified) :
    niveau = N3 — Ré-exécutable et stable
sinon si C8 = verified et C9 = verified :
    niveau = N2 — Ré-exécutable
sinon si C5 = verified et au moins deux critères parmi C1, C2, C3 sont verified :
    niveau = N1 — Documenté, non exécuté
sinon :
    niveau = N0 — Non exploitable
```

N3 est testé avant N2, car N3 ajoute une condition de stabilité ou de conformité à une exécution réussie. Lorsque C9 est non évaluable, l’audit est explicitement hors échelle : il ne reçoit pas artificiellement N0 et ne doit pas être comparé comme un niveau ordinal.

## 7. Lecture et usage du modèle

Le modèle conduit à présenter chaque audit avec :

1. la cible et son commit ou empreinte ;
2. le vecteur complet des états C1–C12, avec points et preuves ;
3. le niveau ordinal, ou la mention « non évaluable (hors échelle) » ;
4. le score indicatif accompagné de la couverture ;
5. les critères non évalués et leurs raisons ;
6. les limites et vérifications humaines nécessaires.

Les heuristiques statiques peuvent produire des faux positifs ou des faux négatifs. Les alertes — notamment sur les imports, l’archivage ou les dépendances — doivent être confrontées au dépôt et aux preuves avant d’être interprétées.

## 8. Limites

- Le modèle mesure la ré-exécutabilité technique, pas la validité scientifique ni la reproductibilité complète.
- Deux exécutions identiques ne prouvent pas que les résultats sont scientifiquement valides.
- Les résultats dépendent de la commande identifiée, des fichiers de dépendances, de l’image, du cache et de l’environnement d’exécution.
- Un critère non évaluable traduit une limite des éléments disponibles ; il ne doit pas être transformé en échec.
- La grille actuelle est `grid-v0.9` : ses critères et poids doivent être considérés comme la version implémentée, et non comme une vérité universelle.

## Références du projet

- Grille détaillée : [`../conception/PHASE4_grille_evaluation.md`](../conception/PHASE4_grille_evaluation.md)
- Implémentation du scoring : [`../reproaudit/scoring.py`](../reproaudit/scoring.py)
- Schéma d’architecture : [`./diagramme_architecture_reproaudit.svg`](./diagramme_architecture_reproaudit.svg)
