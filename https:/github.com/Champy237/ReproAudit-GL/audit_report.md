# Rapport d'audit ReproAudit-GL

- **Outil** : 0.1.1
- **Grille** : grid-v0.9
- **Date** : 2026-12-02T09:34:44Z
- **Cible** : `https://github.com/pypa/sampleproject`
- **Commit / hash** : `621e4974ca25ce531773def586ba3ed8e736b3fc`
- **Mode** : online

## Synthèse

- **Niveau** : **N0** — Non exploitable
- **Score indicatif** : 39/100 sur 90 % du périmètre

## Critères

| ID | Critère | État | Points | Preuve |
|----|---------|------|--------|--------|
| C1 | Structure du README.md | failed | 4.0/10 | README présent |
| C2 | Licence et métadonnées | verified | 5.0/5 | LICENSE.txt |
| C3 | Organisation, données, tests | failed | 7.0/10 | dossiers: src, tests; tests présents |
| C4 | Archivage pérenne | failed | 0.0/5 | Aucun DOI / Software Heritage détecté |
| C5 | Déclaration de l'environnement | verified | 7.0/10 | Fichier(s) de dépendances: pyproject.toml |
| C6 | Épinglage des versions | failed | 0.0/10 | Épinglage 0/3 (0%); non épinglées: check-manifest, coverage, peppercorn |
| C7 | Complétude des imports | failed | 0.0/10 | Imports non déclarés: nox |
| C8 | Construction de l'environnement | verified | 10.0/10 | Construction réussie |
| C9 | Exécution sans erreur fatale | failed | 0.0/15 | Échec exécution (exit 127): pytest -q |
| C10 | Déterminisme (statique) et portabilité | failed | 2.0/5 | aucune graine; pas de chemin absolu |
| C11 | Stabilité observée | not_evaluable | 0.0/5 | C9 en échec ou non conclu _C9 non évaluable ou en échec_ |
| C12 | Conformité aux sorties attendues | not_evaluable | 0.0/5 | Aucune sortie attendue déclarée _Aucune sortie attendue déclarée_ |

## Ce que cet audit ne vérifie pas

- Ne certifie pas la validité scientifique des résultats
- N'attribue aucun badge ACM
- Mesure la ré-exécutabilité technique, pas la reproductibilité complète
- Imports non déclarés détectés: nox
