# Phase 1 — Cadrage de ReproAudit-GL

**Statut :** à valider par le groupe  
**Source :** `cahier_des_charges_techniques_reproaudit_gl_v2.md`  
**Prochaine étape :** Phase 2 (entrées / sorties / CLI) — seulement après validation

---

## 1. Problème

Beaucoup d’artefacts de recherche (articles, mémoires) sont publiés sur GitHub, mais sont difficiles à **ré-exécuter** : README incomplet, dépendances floues, pas de commande claire, environnement non isolé.

Un évaluateur humain perd du temps à tout vérifier à la main.

**Problème formulé :**  
Comment assister un évaluateur humain pour vérifier automatiquement la **ré-exécutabilité technique** d’un dépôt de recherche, avec des preuves et sans sur-promettre ?

---

## 2. Objectif du cas pratique

Construire l’outil **ReproAudit-GL** qui :

1. prend un dépôt (URL Git, dossier local, ou `.zip`) ;
2. l’analyse (documentation, structure, dépendances, code) ;
3. tente une exécution isolée (Docker) ;
4. produit un **rapport d’audit** avec états, preuves, niveau N0–N3.

### Ce que l’outil EST

- un assistant d’audit technique ;
- un collecteur de preuves vérifiables ;
- le cas pratique du chapitre (section 6).

### Ce que l’outil N’EST PAS

- un juge de la qualité scientifique d’un article ;
- un attributaire de badges ACM ;
- une preuve que les résultats de l’article sont « vrais ».

**Terminologie :** on mesure la **ré-exécutabilité technique**, pas la reproductibilité scientifique complète (ACM 2020).

---

## 3. Utilisateur cible

| Qui | Besoin |
|-----|--------|
| Évaluateur / rapporteur | Savoir vite si un dépôt se relance |
| Groupe 15 | Prototype + démo + données pour l’étude |
| Lecteur du chapitre | Voir un exemple concret |

**Scénario simple :**  
donner un dépôt → lancer l’audit → lire le rapport → décider manuellement.

---

## 4. Périmètre MVP (2 semaines)

### Inclus

- Langage : **Python** (`.py` et `.ipynb`)
- Entrées : URL Git, dossier local, archive `.zip`
- Analyse documentaire et structurelle
- Analyse des dépendances / environnement
- Exécution en bac à sable Docker (2 runs)
- Rapport : JSON + Markdown/HTML
- Mode démo hors ligne (dépôt pré-caché)

### Exclus

- Autres langages (R, Java…) → *Non évaluable*
- GPU, données propriétaires, clés API → *Non évaluable*
- Attribution de badges ACM
- Module LLM (optionnel plus tard, hors score)

---

## 5. Alignement avec les 4 piliers du thème

| Pilier | Rôle dans le cas pratique |
|--------|---------------------------|
| Design Science Research (DSR) | Conception de l’artefact ReproAudit-GL |
| Software Analytics | Analyse statique des dépôts |
| Méthode expérimentale | Comparaison outil vs évaluateurs humains |
| Reproductibilité | Objet mesuré (ré-exécutabilité technique) |

---

## 6. Décisions à valider (groupe)

Cochez / complétez :

| ID | Décision | Proposition | Validé ? |
|----|----------|-------------|----------|
| D1 | Langage cible MVP | Python uniquement | ☐ |
| D2 | Entrée prioritaire pour la démo | Dossier local pré-cloné | ☐ |
| D3 | Docker | Obligatoire pour les critères d’exécution (C8–C12) | ☐ |
| D4 | Module LLM | Après le MVP, hors score | ☐ |
| D5 | Nom du produit | ReproAudit-GL | ☐ |

---

## 7. Critère de fin de Phase 1

La Phase 1 est **terminée** quand le groupe valide à l’unisson :

> On audite des dépôts Python.  
> On produit un rapport de ré-exécutabilité technique (états + N0–N3).  
> On ne certifie pas la science.  
> On comparera ensuite l’outil à des juges humains.

---

## 8. Suite

**Ne pas coder tant que cette page n’est pas validée.**

Prochaine phase : **Phase 2 — Entrées, commande CLI, format du rapport.**
