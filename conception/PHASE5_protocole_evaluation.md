# Phase 5 — Protocole d’évaluation (étude pilote)

**Statut :** à valider par le groupe  
**Source :** §7 du cahier des charges  
**Prérequis :** Phases 1–4 validées  
**Prochaine étape :** Phase 6 (implémentation code) — seulement après validation

---

## 1. Objectif de cette phase

Définir **comment on prouve** que ReproAudit-GL est utile :

- quelles questions on pose ;
- quels dépôts on teste ;
- qui évalue (humains vs outil) ;
- quelles métriques on calcule ;
- quand on gèle le protocole.

Ce n’est **pas** une expérience contrôlée généralisable : c’est une **étude pilote** (ordres de grandeur + limites).

Dans le chapitre, cela alimente surtout la **section 6** (cas pratique).

---

## 2. Questions de recherche

| ID | Question | Sortie attendue |
|----|----------|-----------------|
| **QR1** | Accord outil ↔ consensus humain sur N0–N3, comparé à l’accord humain↔humain ? | κ pondéré + IC bootstrap |
| **QR2** | Précision / rappel de l’outil sur les anomalies techniques ? | Par type d’anomalie / critère |
| **QR3** | Gain ou perte de **temps humain total** avec l’outil ? | Minutes humaines (pas secondes machine) |
| **QR4** | (exploratoire) Un LLM proche des humains sur les critères documentaires ? | κ + stabilité (3 runs) — optionnel |

---

## 3. Banc d’essai (corpus)

### Taille

| Jeu | Nombre | Usage |
|-----|--------|--------|
| Calibration | **4** | Former les humains + régler l’outil ; **exclus** de l’analyse finale |
| Test | **12** | Campagne + analyses |
| **Total tiré** | **16** | |

Répartition test visée : **4 dépôts × 3 strates**.

### Critères d’inclusion

- dépôt public ;
- code surtout **Python** (`.py` / `.ipynb`) ;
- lié à un article ou mémoire de génie logiciel ;
- README présent ;
- accessible au moment du tirage.

### Exclusion

- autre langage dominant → exclu (motif consigné).

### « Non évaluable » volontaires

Au plus **2** dépôts GPU / données propriétaires, identifiés comme tels, pour tester l’étiquette *Non évaluable* (comptés dans la couverture).

### Strates par provenance (indépendantes de ce que mesure l’outil)

| Strate | Contenu |
|--------|---------|
| **S1** | Artefacts d’articles **avec** badge ACM (ICSE, MSR, FSE…) |
| **S2** | Artefacts des mêmes conférences / années **sans** badge, avec lien dépôt |
| **S3** | Dépôts de mémoires de Master (notamment locaux) |

### Échantillonnage

1. Construire une **base d’échantillonnage** documentée (liste articles + liens).  
2. Tirage **aléatoire à graine fixée** (`sample_benchmark.py`, graine publiée).  
3. **Ne pas** écarter un dépôt parce qu’il est « cassé » ou « propre ».  
4. Règle d’arrêt : si un niveau N0–N3 est absent → **signaler comme limite**, ne pas forcer le tirage.

---

## 4. Évaluateurs humains

| Règle | Détail |
|-------|--------|
| Qui | ≥ **2 évaluateurs externes** au Groupe 15 (ex. groupe rapporteur) |
| Qui ne juge pas le test | Les membres du Groupe 15 (concepteurs) |
| Formation | Sur les **4 dépôts de calibration** + grille Phase 4 |
| Aveugle | **Sans** voir la sortie de ReproAudit-GL |
| Indépendance | Jugent séparément d’abord |
| Consensus | Après : discussion ou 3ᵉ évaluateur |
| Grille | **Mêmes** définitions C1–C12 et N0–N3 que l’outil |

Pour QR2 : les humains donnent aussi un jugement de référence **par critère / anomalie**.

---

## 5. Déroulement de la campagne

```text
1. Calibration (4 dépôts) → former humains + ajuster règles outil
2. GEL → étiquettes grid-v1.0 + tool-v1.0 (date + empreintes)
3. Campagne test (12 dépôts) en parallèle :
      - humains en aveugle
      - outil automatisé
      - (optionnel) LLM ×3 runs / dépôt
4. Consensus humain
5. Analyses (κ, précision/rappel, temps, sensibilité)
6. Toute modif post-gel = déviation rapportée
```

### Contenu du gel (`grid-v1.0`, `tool-v1.0`)

- grille + poids ;
- définitions N0–N3 ;
- règles de l’outil ;
- timeouts ;
- analyses prévues ;
- prompts LLM si utilisés.

---

## 6. Métriques (ce qu’on calcule)

### QR1 — Accord sur le niveau

1. **Humain–humain d’abord** : κ de Cohen **pondéré quadratique** + % accord + matrice de confusion.  
   Si κ humain faible → discuter la grille avant de juger l’outil.
2. **Outil–consensus** : même κ + **IC bootstrap** (n de tirages fixé au gel).  
   Dépôts « Non évaluable » : **exclus du κ**, rapportés à part.  
   n=12 → intervalles larges : l’assumer.

### QR2 — Détection d’anomalies

Précision / rappel au niveau des critères, contre le jugement humain, pour au minimum :

- dépendances manquantes ;
- échec de construction / d’exécution ;
- graines absentes ;
- chemins absolus.

### QR3 — Temps humain

Comparer :

- temps humain **sans** outil (grille manuelle seule) ;
- temps humain **avec** outil (lire rapport + vérifier preuves + décider).

Le temps machine (clone, build, run) est rapporté **à part**, avec état du cache.

Organisation : autres évaluateurs, **ou** mêmes évaluateurs après délai + ordre contrebalancé (choix fixé au gel).

### QR4 — LLM (optionnel / exploratoire)

- entrée : README + arborescence (pas le rapport outil) ;
- sortie : critères documentaires ;
- 3 exécutions / dépôt, paramètres figés ;
- journal complet (modèle, version, prompt hash, sortie brute) ;
- résultats présentés comme exploratoires.

### Ablation RF-10 (si module suggestion de commande)

Proportion de dépôts passant de « Non évaluable (pas de commande) » → évaluable + exactitude des commandes proposées.

### Sensibilité des poids (§7.7)

Recalculer le score indicatif avec 3 jeux :

1. poids de la grille ;  
2. poids uniformes ;  
3. poids orientés exécution.

Comparer les classements (Kendall).  
**N0–N3 ne change pas** (règles, pas poids).

---

## 7. Menaces à la validité (à écrire dans le chapitre)

| Type | Menace | Parade |
|------|--------|--------|
| Construit | Ré-exécutabilité ≠ reproductibilité ; poids conventionnels | Terminologie claire + sensibilité |
| Interne | Biais sélection / évaluateurs / apprentissage | Strates + graine + aveugle + gel |
| Externe | Python only, n=12, GPU hors scope | Pilote assumé, pas de généralisation |
| Conclusion | IC larges, κ instable | Bootstrap + κ humain en référence |
| Fiabilité | Réseau, Docker, LLM non déterministe | Versions figées, double run, 3× LLM |
| Limites outil | Pas de jugement scientifique / GPU | Non évaluable + section limites |

---

## 8. Éthique

- respecter les licences ;
- ne pas republier le code des tiers (références + résultats agrégés seulement) ;
- formuler des constats sur la **ré-exécutabilité technique**, pas un jugement sur les auteurs ;
- envisager l’anonymisation des dépôts en cas d’échec dans le chapitre.

---

## 9. Décisions à valider (groupe)

| ID | Décision | Proposition | Validé ? |
|----|----------|-------------|----------|
| P1 | Étude pilote (pas expérience généralisable) | Oui | ☐ |
| P2 | 12 test + 4 calibration ; 3 strates S1–S3 | Oui | ☐ |
| P3 | ≥ 2 évaluateurs externes en aveugle | Oui | ☐ |
| P4 | Gel `grid-v1.0` / `tool-v1.0` avant campagne test | Oui | ☐ |
| P5 | QR1–QR3 obligatoires ; QR4 LLM optionnel | Oui | ☐ |
| P6 | Contacter les évaluateurs dès maintenant | Oui | ☐ |

---

## 10. Critère de fin de Phase 5

Le groupe peut répondre :

1. Combien de dépôts test / calibration ?  
2. Qui note le jeu de test ?  
3. Que compare-t-on (N0–N3) ?  
4. Qu’est-ce que le gel empêchera de changer en silence ?

Checklist action immédiate :

- [ ] Contacter 2+ évaluateurs externes  
- [ ] Commencer la liste d’échantillonnage (S1 / S2 / S3)  
- [ ] Choisir et publier la graine de tirage (plus tard avec le script)

---

## 11. Suite

**Phase 6 = code** (premier MVP selon Phases 2–4).

Ordre d’implémentation recommandé en Phase 6 :

1. scaffold CLI + modèles de données  
2. Module 1 (statique)  
3. Module 2 (dépendances)  
4. Module 4 (scoring + rapports) sur preuves partielles  
5. Module 3 (Docker)  
6. dépôt démo + tests  

Dire **« Phase 5 validée »** puis **« on passe à la Phase 6 »** pour démarrer le code.
