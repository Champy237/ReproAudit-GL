# Speech — Cas pratique uniquement : ReproAudit-GL

**Usage :** présentation / démonstration du prototype (environ **6 à 8 minutes**)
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

## 4. Démonstration live — dépôt contrôlé (2–3 min)

### Préparation

Vérifier Docker avant de commencer l’enregistrement :

```bash
docker info
```

Si nécessaire, précharger l’image avant la vidéo afin de réduire l’attente :

```bash
docker pull python:3.11-slim
```

### Lancement

« Je lance l’audit complet sur notre dépôt de démonstration, sans désactiver la sandbox. »

```bash
source .venv/bin/activate
reproaudit audit ./examples/demo_repo -o ./audit_output_demo_complet
```

Le dépôt est contrôlé : la commande doit réussir deux fois et écrire `out.txt`.
Ne pas annoncer ces résultats avant de les avoir observés dans cette exécution.

### Ce qu’on montre à l’écran

1. **Terminal** : `Build=OK` ou l’échec réel, la commande résolue, `exit1` et `exit2`, puis `hashes_match`.
2. **Preuves détaillées** : ouvrir `sandbox_evidence.json` pour montrer `build_ok`, `run1_exit`, `run2_exit`, `run1_hashes`, `run2_hashes` et `expected_outputs_match`.

   ```bash
   python -m json.tool ./audit_output_demo_complet/sandbox_evidence.json
   ```

   Pour cette démo, la sortie attendue est `out.txt` avec le SHA-256 déclaré dans `examples/demo_repo/reproaudit.yml` (`dc51b8c96c2d745df3bd5590d990230a482fd247123599548e0632fdbf97fc22`). Présenter les codes et empreintes **observés**, même s’ils diffèrent des attentes.

3. **Rapport** : afficher le tableau complet C1–C12 dans `audit_report.md` ou `audit_report.html`, puis indiquer le niveau, le score, la couverture et les critères `not_evaluable`. Ouvrir le JSON si une preuve détaillée est nécessaire.

   ```bash
   cat ./audit_output_demo_complet/audit_report.md
   ```

« Vous voyez : chaque verdict est justifié. Ce n’est pas une boîte noire. »

Ne résume pas le résultat par le score seul : **100/100 sur 45 % n’équivaut pas à 100/100 sur 100 %**. La démo n’a pas d’archive autonome ; C4 peut donc rester en échec, même si le projet parent a un DOI.

## 5. Deuxième cas — dépôt réel JUS_FRUITS (1–2 min)

Le dépôt contrôlé vérifie un comportement attendu ; un dépôt réel sert plutôt à discuter les limites des heuristiques et les faux positifs/faux négatifs. Pour JUS_FRUITS, montrer le rapport réellement produit, en précisant le commit audité et la date. Ne pas présenter ce dépôt comme un jeu de vérité terrain ni généraliser son résultat.

Si tu relances l’audit, remplace `CHEMIN_LOCAL_JUS_FRUITS` par le chemin réel :

```bash
reproaudit audit CHEMIN_LOCAL_JUS_FRUITS -o ./audit_output_jus_fruits
```

Discuter en particulier C7 avec les fichiers concernés : un import peut être standard, local, optionnel, utilisé seulement par les tests ou associé à un nom de paquet différent. Toute conclusion doit être vérifiée par un humain et reliée à une preuve.

## 6. Repli si Docker échoue le jour J

Si Docker échoue, montrer l’erreur sans la masquer. Une vidéo de secours est acceptable seulement si elle montre une exécution réellement enregistrée. L’annoncer explicitement comme **« exécution enregistrée »**, et afficher sa date, le commit audité et le rapport correspondant. Ne pas laisser croire qu’il s’agit d’une exécution live.

`--skip-sandbox` reste un recours pour montrer l’analyse statique seulement ; les critères d’exécution restent non évaluables. Ce n’est pas le lancement principal ni un substitut à la démonstration complète.

---

## 7. Résultat / lecture du verdict (40 s)

Le rapport donne :

- un **état par critère** (C1 à C12) ;
- un **niveau** :
  - **N3** : ré-exécutable et stable  
  - **N2** : ré-exécutable  
  - **N1** : documenté mais non exécuté  
  - **N0** : non exploitable  
  - ou **hors échelle** si non évaluable ;
- un **score indicatif** + le pourcentage du périmètre réellement évalué.
- le **vecteur complet C1–C12** et les critères non évalués, sans les confondre avec des échecs.

Sans Docker, les critères d’exécution sont `not_evaluable` : le rapport décrit alors une analyse statique, pas une ré-exécution complète.

---

## 8. Closing (20–30 s)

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
- [ ] `docker info` fonctionne sans erreur de permission
- [ ] image `python:3.11-slim` préchargée ou état du cache connu
- [ ] audit complet Docker testé (sans `--skip-sandbox`)
- [ ] dossier de sortie neuf, rapport et `sandbox_evidence.json` de cette exécution prêts
- [ ] build, deux codes de sortie et empreintes vérifiés dans les preuves
- [ ] tableau C1–C12, couverture et critères non évalués prêts à commenter
- [ ] rapport réel JUS_FRUITS préparé avec commit et date, ou limites de disponibilité annoncées
- [ ] si vidéo de secours : signalée comme exécution enregistrée, avec date et commit
- [ ] phrase d’ouverture et de closing mémorisées  
