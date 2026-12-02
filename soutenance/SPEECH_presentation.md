# Speech de présentation — ReproAudit-GL

**Groupe 15** — Méthodologie de recherche scientifique en génie logiciel  
**INF4027** — Génie logiciel à l’ère de l’intelligence artificielle  
**Format :** ~20 minutes d’exposé + ~5 minutes de démonstration  
**Durée parlée estimée :** lire à voix haute une fois et chronométrer (ajuster si trop long)

---

## Avant de commencer (30 s)

Bonjour à tous.  
Nous sommes le **Groupe 15**, et notre thème est la **méthodologie de recherche scientifique en génie logiciel**.

Notre fil conducteur est la **reproductibilité**.  
Notre cas pratique s’appelle **ReproAudit-GL** : un outil d’aide à l’évaluation de la **ré-exécutabilité technique** des artefacts de recherche, principalement en Python.

---

## 1. Problème et motivation (3 min)

En génie logiciel empirique, publier le code ne suffit plus.  
Un artefact peut être « disponible » sur GitHub, et pourtant **impossible à relancer** : README incomplet, dépendances non épinglées, commande d’exécution absente, environnement non isolé, résultats non stables.

Le problème n’est pas seulement pratique : il touche la **confiance scientifique**.  
Si un tiers ne peut pas ré-exécuter le code, il devient difficile de vérifier, comparer ou étendre les résultats.

Nous précisons tout de suite notre posture, importante pour un travail de niveau Master :

> **ReproAudit-GL ne certifie pas la validité scientifique d’un article.**  
> Il ne délivre **aucun badge ACM**.  
> Il automatise la collecte de **preuves techniques** pour assister l’évaluateur humain.

Selon la terminologie ACM depuis 2020 :
- **répétabilité** : même équipe, même dispositif ;
- **reproductibilité** : autre équipe, même dispositif ;
- **réplicabilité** : autre équipe, dispositif différent.

Notre outil exécute le code d’un tiers sur un dispositif contrôlé : il mesure surtout la **ré-exécutabilité technique**, étape préalable à la reproductibilité.

---

## 2. Ancrage méthodologique — les 4 piliers (4 min)

Notre sujet est transversal. Le cas pratique mobilise **quatre piliers** :

### Design Science Research (DSR)
Nous concevons un **artefact** — ReproAudit-GL — selon une logique DSR : identifier un problème, définir des objectifs, concevoir, démontrer, évaluer, communiquer.

### Software Analytics
Nous analysons des dépôts de façon **statique** : structure, métadonnées, dépendances, AST du code Python et des notebooks.

### Méthodes expérimentales / étude d’évaluation
Nous ne prétendons pas à une expérience contrôlée généralisable.  
Nous prévoyons une **étude pilote** : comparer les niveaux N0–N3 de l’outil au jugement d’évaluateurs humains en aveugle.

### Reproductibilité
C’est à la fois **l’objet étudié** et la contrainte de qualité de notre propre livrable : paquet reproductible, démo hors ligne possible, honnêteté sur les limites.

L’IA entre aussi dans le cadre du workshop : comme outil du chercheur et comme objet d’étude (non-déterminisme, modèles fermés). Un module LLM est envisagé, mais n’est pas implémenté dans le MVP présenté aujourd’hui.

---

## 3. Proposition : ReproAudit-GL (5 min)

### Entrées
L’outil accepte :
- un **dossier local** ;
- une **URL Git** (GitHub/GitLab) ;
- une archive **`.zip`**.

### Pipeline
Quatre modules séquentiels :

1. **Analyse statique et documentaire**  
   README, licence, structure, graines aléatoires, chemins absolus, indices GPU / données / clés, DOI.

2. **Analyse des dépendances**  
   `requirements.txt`, `pyproject.toml`, `Dockerfile`, ratio d’épinglage, imports non déclarés, version Python / image cible.

3. **Sandbox Docker**  
   Installation puis **double exécution** isolée, comparaison des empreintes SHA-256 des sorties.

4. **Scoring et rapports**  
   Pour chaque critère : **Vérifié / Échec / Non évaluable** + preuve.  
   Puis niveau ordinal **N0–N3**, score indicatif avec **taux de couverture**, exports JSON, Markdown et HTML.

### Point clé de conception
**Non évaluable n’est pas un zéro.**  
Si l’outil ne peut pas juger honnêtement — par exemple GPU requis, pas de commande, Docker absent — il le dit.  
Cela évite de sanctionner injustement un dépôt hors périmètre.

Le **niveau N0–N3** est le verdict principal pour l’étude.  
Le **score sur 100** n’est qu’un indicateur secondaire de lecture rapide.

---

## 4. Évaluation prévue (3 min)

Avec environ **12 dépôts de test** et **4 de calibration**, nous parlons d’**étude pilote**, pas de généralisation.

Questions de recherche principales :
- **QR1 :** accord outil ↔ consensus humain sur N0–N3, comparé à l’accord humain–humain ;
- **QR2 :** précision / rappel sur les anomalies techniques ;
- **QR3 :** gain ou perte de **temps humain total** avec l’outil.

Les évaluateurs humains sont **externes** au groupe, formés sur la même grille, **sans voir** la sortie de l’outil.  
Avant la campagne : gel du protocole (`grid-v1.0`, `tool-v1.0`).

Nous documentons aussi les menaces à la validité : construit, interne, externe, conclusion — notamment le fait que Python seul et un petit n limitent la portée.

---

## 5. Livrables et état du MVP (2 min)

Aujourd’hui, le MVP fonctionne en ligne de commande :

```bash
reproaudit audit <cible> [--skip-sandbox] -o ./sortie
```

Il produit un rapport autonome HTML — **sans serveur web**.  
C’est volontaire : simple à démontrer, adapté à un poste modeste et à un mode hors ligne sur dépôt pré-caché.

Le code, le README, le dépôt de démo et les tests sont versionnés.  
Une interface graphique pourra venir en extension, mais **l’essentiel scientifique est déjà là** : pipeline, grille, preuves, honnêteté des limites.

---

## 6. Transition vers la démo (20 s)

Nous allons maintenant montrer ReproAudit-GL sur un dépôt de démonstration.

Vous allez voir :
1. le lancement de l’audit ;
2. le résumé terminal (critères, niveau, couverture) ;
3. le rapport HTML avec une preuve concrète ;
4. un critère « Non évaluable » expliqué.

---

# Script de démonstration (5 min)

*(Parler lentement, pointer l’écran.)*

### Avant l’enregistrement

Vérifier que `docker info` fonctionne. Si l’image n’est pas en cache, la télécharger avant de filmer :

```bash
docker pull python:3.11-slim
```

### Minute 0–1 — Lancement

« Nous activons l’environnement, puis nous lançons l’audit sur `examples/demo_repo`. »

```bash
source .venv/bin/activate
reproaudit audit ./examples/demo_repo -o ./audit_output_cas_pratique
```

Ne pas annoncer un niveau à l’avance : lire le résultat réellement produit par l’audit.

### Minute 1–2 — Lecture du terminal

« Voici le résultat du build, puis les codes de sortie des deux exécutions.
Le tableau présente ensuite les preuves statiques, les critères d’exécution et la grille C1 à C12.

Nous lisons le **niveau**, le **score avec couverture** et la comparaison des sorties. Un critère non évaluable est accompagné de sa raison ; l’outil ne le transforme pas en échec. »

### Minute 2–4 — Rapport HTML

Ouvrir `audit_output_cas_pratique/audit_report.html`.

« Dans le rapport, chaque critère a un état et une **preuve**.  
Montrer une preuve vérifiée et un critère d’exécution avec son résultat réel.

Et surtout la section obligatoire : **Ce que cet audit ne vérifie pas**.  
Nous refusons de sur-promettre. »

### Minute 4–5 — Ouverture et conclusion de démo

« Le même outil accepte aussi une URL GitHub ou un fichier zip.  
Pour la soutenance, nous privilégions un dépôt pré-cloné pour rester sous 60 secondes. »

---

## 7. Conclusion de l’exposé (2 min)

Pour conclure :

1. La reproductibilité est un enjeu central de la recherche en génie logiciel à l’ère de l’IA.  
2. Avant de parler de résultats reproduits, il faut souvent vérifier la **ré-exécutabilité technique**.  
3. **ReproAudit-GL** automatise cette vérification sous forme de preuves, d’états et d’un niveau N0–N3.  
4. Notre contribution n’est pas un gadget : c’est un artefact DSR, ancré dans l’analytics de dépôts, évaluable empiriquement, et conçu avec une **posture épistémologique honnête**.

Nous restons disponibles pour vos questions — sur la grille, le protocole d’évaluation, ou les limites de l’outil.

**Merci de votre attention.**

---

## Aide mémoire — phrases clés (à garder)

- « Disponible sur GitHub ≠ ré-exécutable. »
- « Non évaluable ≠ échec. »
- « Pas de badge ACM, pas de verdict scientifique. »
- « N0–N3 pour l’étude ; score /100 seulement indicatif. »
- « L’outil sert le chapitre, pas l’inverse. »

---

## Timing cible

| Bloc | Durée |
|------|------:|
| Accroche + problème | 3 min |
| 4 piliers | 4 min |
| Outil / conception | 5 min |
| Évaluation | 3 min |
| MVP + transition | 2 min |
| Conclusion | 2 min |
| **Sous-total exposé** | **~19 min** |
| Démo | 5 min |
| **Total** | **~24 min** |

*(Hors questions du jury.)*

---

## Checklist jour J

- [ ] `.venv` activable rapidement  
- [ ] `./examples/demo_repo` présent  
- [ ] Commande de démo testée le matin  
- [ ] `audit_report.html` d’une run récente en secours  
- [ ] Audit Docker complet testé sans `--skip-sandbox`
- [ ] Résultats réels (build, codes de sortie, empreintes, couverture) notés
- [ ] Vidéo de secours enregistrée, clairement identifiée comme enregistrement antérieur (pas une démonstration live).
- [ ] Ce speech chronométré une fois à voix haute  
