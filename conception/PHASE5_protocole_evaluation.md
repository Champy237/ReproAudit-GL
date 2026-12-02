# Phase 5 — Protocole d’évaluation (étude pilote)

**Statut du protocole :** à valider par le groupe
**Source :** §7 du cahier des charges  
**Prérequis :** Phases 1–4 validées  
**Statut de l’étude :** protocole proposé ; aucune métrique d’évaluation humaine ne doit être annoncée avant la campagne.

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

## 2. Question principale et analyses exploratoires

| ID | Question | Sortie attendue |
|----|----------|-----------------|
| **Question principale (QR1)** | Sur les 12 dépôts de test, quel est l’accord entre le niveau N0–N3 attribué par l’outil et le consensus humain ? | κ pondéré quadratique, accord brut, matrice de confusion et intervalle d’incertitude |
| **QR2 (exploratoire)** | Comment l’outil détecte-t-il les anomalies techniques par critère ? | Précision/rappel descriptifs, effectifs et adjudications |
| **QR3 (exploratoire)** | Quel temps humain est observé avec et sans outil ? | Minutes humaines, effectifs et dispersion |
| **QR4 (exploratoire, optionnel)** | Comment un LLM se compare-t-il aux humains sur les critères documentaires ? | κ descriptif et stabilité sur 3 runs |

Avec seulement **12 dépôts de test**, les conclusions et le κ seront incertains : les intervalles seront larges, et le κ peut varier fortement selon la prévalence et la répartition des niveaux. Présenter les effectifs, l’accord brut et la matrice de confusion avec le κ ; ne pas tirer de conclusion généralisable. Les quatre dépôts de calibration sont exclus de l’analyse principale.

---

## 3. Banc d’essai (corpus)

### Taille

| Jeu | Nombre | Usage |
|-----|--------|--------|
| Calibration | **4** | Former les humains + régler l’outil ; **exclus** de l’analyse finale |
| Test | **12** | Campagne + analyses |
| **Total tiré** | **16** | 12 dépôts dans l’analyse de test ; calibration exclue |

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
| Qui | ≥ **2 évaluateurs indépendants**, externes au Groupe 15 (ex. groupe rapporteur) |
| Qui ne juge pas le test | Les membres du Groupe 15 (concepteurs) |
| Formation | Sur les **4 dépôts de calibration** + grille Phase 4 |
| Aveugle | **Sans** voir la sortie de ReproAudit-GL |
| Indépendance | Jugent séparément d’abord |
| Consensus | Après notation indépendante : discussion ou 3ᵉ évaluateur ; conserver les jugements initiaux |
| Grille | **Mêmes** définitions C1–C12 et N0–N3 que l’outil |

Les évaluateurs consignent leurs verdicts avant de voir la sortie de l’outil. Pour QR2, ils donnent aussi un jugement de référence par critère/anomalie. Le consensus humain est établi ensuite, avec les preuves et les désaccords conservés.

---

## 5. Déroulement de la campagne

```text
1. Calibration (4 dépôts) → former les évaluateurs et régler le protocole
2. GEL avant test → grille réellement utilisée, version/commit exacts de l’outil, image, timeouts, règles et métriques
3. Campagne test (12 dépôts) :
      - humains en aveugle
      - outil automatisé
      - (optionnel) LLM ×3 runs / dépôt
4. Consensus humain, établi avant de révéler les verdicts de l’outil
5. Révélation des verdicts outil puis adjudication des divergences
6. Analyse principale QR1 ; analyses QR2–QR4 et sensibilité exploratoires
7. Toute modif post-gel = déviation rapportée
```

Le gel porte sur les versions réellement employées. À ce jour, la version publiée de l’outil est `0.1.1` et la grille implémentée est `grid-v0.9` ; ne pas présenter `grid-v1.0` ou `tool-v1.0` comme déjà actifs. Si une nouvelle grille est définie après calibration, la versionner et documenter le changement avant le test.

### Contenu du gel

- grille + poids ;
- définitions N0–N3 ;
- commit/tag exact de l’outil et règles ;
- image Docker et versions de dépendances ;
- timeouts ;
- analyses prévues ;
- prompts LLM si utilisés.

---

## 6. Métriques et adjudication

### QR1 — Analyse principale : accord sur le niveau

1. **Humain–humain d’abord** : κ de Cohen **pondéré quadratique** + % accord + matrice de confusion.  
   Si κ humain faible → discuter la grille avant de juger l’outil.
2. **Outil–consensus** : même κ, accord brut, matrice de confusion et intervalle bootstrap (nombre de tirages fixé au gel).
   Les niveaux « Non évaluable » ne sont pas convertis en N0–N3 ; rapporter leur nombre et leurs motifs à part. Fixer avant l’analyse comment ils sont traités dans le calcul du κ.
3. Rapporter les 12 observations individuellement sous forme anonymisée ou agrégée, les effectifs par niveau et les incertitudes. Avec n=12, interpréter ces estimations comme pilotes/descriptives, pas comme preuve de performance générale.

### QR2 — Détection d’anomalies (exploratoire)

Précision/rappel descriptifs au niveau des critères, contre le consensus humain, pour au minimum :

- dépendances manquantes ;
- échec de construction / d’exécution ;
- graines absentes ;
- chemins absolus.

### Table d’adjudication des divergences (notamment C7)

Une ligne correspond à un dépôt × critère (ou à un import individuel pour C7). Conserver les deux jugements indépendants avant le consensus.

| Dépôt / commit | Critère / anomalie | Détection de l’outil (preuve brute) | Verdict humain A | Verdict humain B | Consensus humain | Classement (TP/FP/FN/TN/NE) | Preuve vérifiée (fichier/ligne/config) | Décision et justification |
|---|---|---|---|---|---|---|---|---|
| [à compléter] | [ex. C7 / import] | [détecté, absent ou NE] | [verdict] | [verdict] | [verdict] | [à compléter] | [chemin, ligne, manifeste, log] | [retenu / corrigé / indécidable + motif] |

Définitions par rapport au consensus humain : **TP**, anomalie signalée et confirmée ; **FP**, anomalie signalée mais non confirmée ; **FN**, anomalie non signalée mais confirmée ; **TN**, absence d’anomalie correctement reconnue. **NE** signifie non évaluable et n’est pas assimilé à TN. Justifier chaque décision avec une preuve traçable.

Pour C7, vérifier notamment : module standard ou local, dépendance optionnelle ou limitée aux tests, imports conditionnels/dynamiques, code vendored, et correspondance entre nom importé et paquet distribué (par exemple `sklearn` / `scikit-learn`). Ne pas conclure à un faux positif à partir du seul nom de l’import.

### QR3 — Temps humain (exploratoire)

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

### Ablation RF-10 (si module suggestion de commande, exploratoire)

Proportion de dépôts passant de « Non évaluable (pas de commande) » → évaluable + exactitude des commandes proposées.

### Sensibilité des poids (§7.7, exploratoire)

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
| Externe | Python only, n=12 en test, GPU hors scope | Pilote assumé, pas de généralisation |
| Conclusion | IC larges, κ instable avec un faible effectif | Accord brut, effectifs, matrice de confusion et intervalles ; conclusions prudentes |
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
| P4 | Gel des versions et du commit réellement utilisés avant campagne test | Oui | ☐ |
| P5 | QR1 principale ; QR2–QR4 exploratoires, LLM optionnel | Oui | ☐ |
| P6 | Contacter les évaluateurs dès maintenant | Oui | ☐ |

---

## 10. Critère de fin du protocole

Avant de lancer le pilote, le groupe peut répondre :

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

La prochaine étape est la préparation du pilote : finaliser le corpus, contacter les évaluateurs, figer le protocole et vérifier la collecte des preuves. La campagne et ses résultats restent à réaliser ; ne rapporter aucune métrique humaine avant leur collecte effective.
