# Phase 4 — Grille d’évaluation (C1–C12, N0–N3)

**Statut :** à valider par le groupe  
**Source :** §4 du cahier des charges  
**Prérequis :** Phases 1–3 validées  
**Prochaine étape :** Phase 5 (protocole d’évaluation) — seulement après validation  
**Version de grille prévue au gel :** `grid-v1.0`

---

## 1. Objectif de cette phase

Figer **comment on note** un dépôt :

- 12 critères (C1–C12) ;
- 3 états possibles par critère ;
- niveau ordinal N0–N3 (comparé aux humains) ;
- score /100 (indicatif seulement).

Cette grille sera codée dans le Module 4 (Phase 6).  
Les évaluateurs humains utiliseront **les mêmes définitions**.

---

## 2. Principes (à ne jamais casser)

1. Sortie principale = **vecteur d’états**, pas un score unique.  
2. Chaque critère a une **preuve**.  
3. **Non évaluable ≠ Échec** (et ≠ 0 forcé).  
4. Le **niveau N0–N3** sert à l’étude (κ avec les humains).  
5. Le **score /100** est secondaire + toujours accompagné de la **couverture**.  
6. Les badges ACM ne sont **pas** attribués.

### Formules du score indicatif

- Vérifié → points du critère  
- Échec → 0  
- Non évaluable → retiré du dénominateur  

```text
score_indicatif = 100 × (points obtenus) / (points des critères évaluables)
couverture      = (points des critères évaluables) / 100
```

Exemple d’affichage :  
`68/100 sur 85 % du périmètre ; 15 % non évaluable (GPU requis)`.

---

## 3. Les 3 états

| État | Signification | Effet score |
|------|---------------|-------------|
| **Vérifié** (`verified`) | Preuve positive selon la règle | + poids (ou fraction) |
| **Échec** (`failed`) | Règle applicable, non satisfaite | 0 |
| **Non évaluable** (`not_evaluable`) | Impossible de juger honnêtement | hors dénominateur |

---

## 4. Critères C1–C12

### Catégorie A — Disponibilité & documentation (30 pts)

| ID | Critère | Poids | Règle de mesure | Non évaluable si… | Preuve |
|----|---------|------:|-----------------|-------------------|--------|
| **C1** | Structure du README | 10 | Présent (+4) ; section Installation (+3) ; section Exécution (+3) | — | Titres détectés |
| **C2** | Licence & métadonnées | 5 | `LICENSE` reconnu **ou** `CITATION.cff` | — | Licence / fichier identifié |
| **C3** | Organisation, données, tests | 10 | Dossiers structurés (+4) ; données ou script de téléchargement (+3) ; tests (+3) | — | Arborescence synthétique |
| **C4** | Archivage pérenne | 5 | DOI Zenodo / Software Heritage / DOI dans `CITATION.cff` ou `.zenodo.json` | — | Identifiant + emplacement |

> Un simple GitHub + README **ne suffit pas** pour C4.

### Catégorie B — Environnement & dépendances (30 pts)

| ID | Critère | Poids | Règle de mesure | Non évaluable si… | Preuve |
|----|---------|------:|-----------------|-------------------|--------|
| **C5** | Déclaration de l’environnement | 10 | `Dockerfile` (+10) **ou** fichier de deps (+7) | Langage non pris en charge | Fichiers détectés |
| **C6** | Épinglage des versions | 10 | `10 × (deps épinglées == / total)` | Aucune dep déclarée **et** aucun import tiers | Liste des non-épinglées |
| **C7** | Complétude des imports | 10 | Aucun import tiers non déclaré | Fichier de deps absent (déjà sanctionné via C5) | Imports manquants |

### Catégorie C — Exécutabilité & stabilité (40 pts)

| ID | Critère | Poids | Règle de mesure | Non évaluable si… | Preuve |
|----|---------|------:|-----------------|-------------------|--------|
| **C8** | Construction de l’environnement | 10 | `docker build` / install réussi | Offline sans cache ; Python indisponible ; GPU / données / clés | Journal + durée |
| **C9** | Exécution sans erreur fatale | 15 | Commande → code retour 0 avant timeout | Aucune commande ; GPU / données / clés ; timeout (non conclusif) | stdout, stderr, exit |
| **C10** | Déterminisme statique & portabilité | 5 | Graines détectées (+3) ; pas de chemin absolu (+2) | Langage non pris en charge | Fichiers / lignes |
| **C11** | Stabilité observée | 5 | SHA-256 identiques sur 2 runs | C9 non évaluable ou échec ; aucun fichier de sortie | Empreintes run1/run2 |
| **C12** | Conformité aux sorties attendues | 5 | Sorties = celles déclarées (`reproaudit.yml`) | Aucune sortie attendue déclarée | Valeurs comparées |

**Total = 100**

### Cas à documenter systématiquement

GPU, données / clés propriétaires, timeout, absence de commande, langage hors scope, offline sans cache, `--skip-sandbox`.

---

## 5. Niveau ordinal N0–N3

Appliquer les règles **dans cet ordre** :

| Niveau | Nom | Règle |
|--------|-----|-------|
| **N3** | Ré-exécutable et stable | C9 Vérifié **et** (C11 Vérifié **ou** C12 Vérifié) |
| **N2** | Ré-exécutable | C8 Vérifié **et** C9 Vérifié |
| **N1** | Documenté, non exécuté | C5 Vérifié **et** au moins 2 parmi {C1, C2, C3} Vérifiés, **sans** atteindre N2 |
| **N0** | Non exploitable | Aucune des conditions précédentes |
| **—** | Non évaluable (hors échelle) | C9 est `not_evaluable` → **pas** de N0–N3 ; exclu du κ ; compté dans la couverture |

Important :
- N3 implique en pratique l’exécution OK ; on teste N3 **avant** N2.
- Si C9 est non évaluable → étiquette spéciale, pas N0.

---

## 6. Lien critères ↔ modules (rappel)

| Critères | Module principal |
|----------|------------------|
| C1–C4, C10 | Module 1 (statique) |
| C5–C7 | Module 2 (dépendances) |
| C8, C9, C11, C12 | Module 3 (sandbox) |
| Tous + N0–N3 + score | Module 4 (scoring) |

---

## 7. Exemple miniature (pour le groupe)

Dépôt avec README OK, licence OK, `requirements.txt` non épinglé, exécution OK, pas de 2e hash stable, pas de sorties attendues.

| Critère | État (exemple) |
|---------|----------------|
| C1 | Vérifié |
| C2 | Vérifié |
| C5 | Vérifié |
| C8 | Vérifié |
| C9 | Vérifié |
| C11 | Échec |
| C12 | Non évaluable |

→ Niveau : **N2** (C8∧C9, mais pas C11/C12)  
→ Score : recalculé seulement sur les critères évaluables.

---

## 8. Décisions à valider (groupe)

| ID | Décision | Proposition | Validé ? |
|----|----------|-------------|----------|
| G1 | 3 états : Vérifié / Échec / Non évaluable | Oui | ☐ |
| G2 | 12 critères et poids du CDC (total 100) | Oui, sans modification pour `grid-v1.0` | ☐ |
| G3 | Niveau N0–N3 selon §5 ci-dessus | Oui | ☐ |
| G4 | Score /100 = indicateur secondaire + couverture | Oui | ☐ |
| G5 | Si C9 non évaluable → hors échelle (pas N0) | Oui | ☐ |

---

## 9. Critère de fin de Phase 4

Le groupe peut :

1. citer les 3 états ;  
2. expliquer la différence N2 vs N3 ;  
3. expliquer pourquoi « Non évaluable » n’est pas un 0 ;  
4. dire quel niveau sert à comparer outil vs humains (**N0–N3**).

---

## 10. Suite

**Ne pas coder tant que cette grille n’est pas validée.**  
Après validation, elle sera gelée plus tard comme `grid-v1.0` (avant la campagne).

Prochaine phase : **Phase 5 — Protocole d’évaluation** (dépôts, humains, métriques).
