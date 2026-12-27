# Audit — Mistral Discovery : 4 problèmes d'Erdős pour moins de 3 $ ?

*Audit généré le 2026-12-27T12:04:48Z par `audit-actu-ia` (Python, bibliothèque standard).*

- Annonce : https://mistral.ai/news/mistral-discovery/
- Release de données : https://github.com/mistral/mistral-5-discovery-release-20261222
- Tarifs : https://mistral.ai/news/mistral-5/ (publiés le 2026-12-17)

## Verdict

> **VÉRIFIÉ — avec réserves.** Coût recalculé : **2,68 $ – 2,70 $**, sous la barre des 3,00 $. Sans cache de prompt : 8,76 $.

## Contrôles automatiques

| Contrôle | Résultat |
|---|---|
| Intégrité SHA-256 des fichiers vs manifest | OK |
| Nombre d'enregistrements et ordre des problèmes | OK |
| Arithmétique des tokens par enregistrement | OK |
| Tokens solveur recalculés depuis les segments | OK |
| Totaux du manifest (tokens) | OK |
| Résumés d'évaluation du manifest (scores, preuves) | OK |

## Chiffres clés — Erdős × Mistral 5 Nano

| Métrique | Valeur |
|---|---:|
| Problèmes / solutions acceptées (relecture auto) | 4 / 4 |
| Tokens d'entrée | 77 587 956 |
| dont tokens en cache | 65 551 104 (84.5 %) |
| dont tokens non cachés | 12 036 852 |
| Tokens de sortie | 2 057 025 |
| Net tokens (bornes) | 13 908 625 – 14 093 877 |
| Coût recalculé (bornes) | 2,68 $ – 2,70 $ |
| Coût sans cache de prompt | 8,76 $ |

### Détail par problème

| Problème | Relecture | Net tokens | Sortie tokens | Coût | Coût sans cache |
|---|---|---:|---:|---:|---:|
| #205 | accepted | 71 742 | 39 967 | 0,02 $ | 0,02 $ |
| #457 | accepted | 4 885 005 | 844 545 | 1,03 $ | 3,68 $ |
| #871 | accepted | 8 966 456 | 1 080 836 | 1,58 $ | 4,76 $ |
| #1202 | accepted | 170 674 | 91 677 | 0,07 $ | 0,30 $ |

## Synthèse du release

| Jeu | Modèle | Mode | Enregistrements | Score non officiel | Preuves acceptées | Tokens nets |
|---|---|---|---:|---:|---:|---:|
| erdos | Mistral 5 Nano | offline_tools | 4 | — | 4 / 4 | 14 093 877 |
| imo_2026 | Mistral 5 Flash | no_tools | 6 | 42 / 42 | 6 / 6 | 1 446 217 |
| imo_2026 | Mistral 5 Nano | no_tools | 6 | 38 / 42 | 5 / 6 | 7 240 795 |
| putnam_2026 | Mistral 5 Flash | no_tools | 12 | 119 / 120 | 11 / 12 | 282 764 |
| putnam_2026 | Mistral 5 Nano | no_tools | 12 | 119 / 120 | 12 / 12 | 256 135 |

## Ce que le code confirme

- Les 5 fichiers du release sont intacts (SHA-256 conformes au manifest, après normalisation LF si besoin).
- Les 40 enregistrements respectent l'arithmétique des tokens et les totaux annoncés.
- Les tokens des tours solveur recalculés depuis les segments correspondent aux métadonnées.
- Aux tarifs publics, les 4 runs Erdős de Mistral 5 Nano coûtent 2,70 $ au maximum — sous 3 $.

## Ce que le code ne prouve pas

- Tokens déclarés par l'éditeur dans le release : le code vérifie leur cohérence interne, il ne mesure pas une consommation réelle.
- Scores et relectures de preuves non officiels (évaluateur automatique Astra) : pas des notes IMO/MAA officielles, pas une formalisation Lean.
- Coût calculé aux tarifs API publics du 17/12/2026 : ne prouve pas la machine utilisée ni le coût matériel.
- Le coût dépend fortement du cache de prompt : sans cache, la facture serait bien plus élevée.
- Les traces Erdős ont été produites avec outils hors-ligne (Python + index littéraire figé avant 2026) : ce n'est pas un test sans outils.

## Repro

```bash
python scripts/fetch_release.py --dest data/mistral-discovery-release
python scripts/audit_mistral_traces.py --data-dir data/mistral-discovery-release/maths_traces --out examples/demo-output
```
