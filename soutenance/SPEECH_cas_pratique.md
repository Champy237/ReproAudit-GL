# Speech — Cas pratique uniquement : ReproAudit-GL

**Usage :** présentation / démonstration du prototype (environ **5 à 8 minutes**)  
**Objectif :** montrer clairement ce que fait l’outil, comment on s’en sert, ce qu’on obtient.

---

## 1. Accroche (30–40 s)

Bonjour.  
Notre cas pratique s’appelle **ReproAudit-GL**.

En une phrase :

> C’est un outil qui audite automatiquement un dépôt de recherche Python pour dire s’il est **techniquement ré-exécutable**, avec des preuves.

Attention :  
nous ne jugeons **pas** si l’article est scientifiquement correct,  
et nous n’attribuons **aucun badge ACM**.  
Nous aidons un évaluateur humain à vérifier la partie technique.

---

## 2. Problème concret (40 s)

Un dépôt peut être sur GitHub et pourtant :

- README incomplet ;
- dépendances mal déclarées ;
- aucune commande claire pour lancer le code ;
- résultats différents d’une exécution à l’autre.

Donc : **publié ≠ ré-exécutable**.  
ReproAudit-GL automatise ce contrôle.

---

## 3. Ce que fait l’outil (1 min)

On lui donne une entrée :
- un **dossier local**, ou
- une **URL GitHub**, ou
- un fichier **`.zip`**.

Ensuite, 4 étapes :

1. **Analyse documentaire / code** — README, licence, structure, graines, chemins absolus  
2. **Analyse des dépendances** — requirements, versions, Python requis  
3. **Exécution Docker** — install + lancement **deux fois** + comparaison des sorties  
4. **Rapport** — critères Vérifié / Échec / Non évaluable + niveau **N0–N3**

Point important :  
si on ne peut pas juger, on met **Non évaluable**, pas zéro.  
Par exemple : pas de Docker, GPU requis, pas de commande trouvée.

---

## 4. Démonstration live (2–3 min)

### Lancement

« Je lance l’audit sur notre dépôt de démo. »

```bash
source .venv/bin/activate
reproaudit audit ./examples/demo_repo --skip-sandbox -o ./audit_output_demo
```

*(Si Docker marche : enlever `--skip-sandbox`.)*

### Ce qu’on montre à l’écran

1. **Terminal**  
   - résumé Module 1 / 2 / 4  
   - tableau des critères  
   - niveau + score avec couverture  

2. **Rapport HTML** (`audit_report.html`)  
   - un critère **Vérifié** avec sa preuve  
   - un critère **Non évaluable** avec la raison  
   - la section **« Ce que cet audit ne vérifie pas »**

« Vous voyez : chaque verdict est justifié. Ce n’est pas une boîte noire. »

### Variantes (10 s, sans forcément les relancer)

« Le même outil marche aussi avec une URL GitHub ou un zip :  
`reproaudit audit https://github.com/...`  
ou `reproaudit audit mon_fichier.zip`. »

---

## 5. Résultat / lecture du verdict (40 s)

Le rapport donne :

- un **état par critère** (C1 à C12) ;
- un **niveau** :
  - **N3** : ré-exécutable et stable  
  - **N2** : ré-exécutable  
  - **N1** : documenté mais non exécuté  
  - **N0** : non exploitable  
  - ou **hors échelle** si non évaluable ;
- un **score indicatif** + le pourcentage du périmètre réellement évalué.

Sans Docker, le niveau peut être `not_evaluable` : c’est **normal**, l’outil refuse de mentir.

---

## 6. Closing (20–30 s)

En résumé, ReproAudit-GL c’est :

1. une entrée = un dépôt ;  
2. une analyse automatique ;  
3. un rapport avec preuves.

Notre cas pratique montre concrètement comment assister l’évaluation de la **ré-exécutabilité technique** des artefacts de recherche.

Merci — des questions sur la démo ?

---

## Version ultra-courte (si on te coupe à 3 min)

1. Problème : GitHub ≠ ré-exécutable  
2. Solution : ReproAudit-GL audite un dépôt Python  
3. Démo : lancer la commande + ouvrir le HTML  
4. Message : preuves + Non évaluable honnête + pas de badge ACM  

---

## Checklist avant de parler

- [ ] `source .venv/bin/activate` testé  
- [ ] commande démo testée  
- [ ] `audit_report.html` prêt à ouvrir  
- [ ] phrase d’ouverture et de closing mémorisées  
