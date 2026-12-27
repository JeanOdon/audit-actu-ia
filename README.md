# audit-actu-ia

Skill d'agent + CLI Python (zéro dépendance) pour **auditer une actu IA en code** :
récupérer les données ouvertes publiées avec l'annonce, vérifier leur intégrité,
recalculer les chiffres clés (tokens, coûts, scores) et écrire un verdict reproductible.

> Utilisé pour l'actu **Mistral Discovery** (22 décembre 2026) : « Mistral 5 Nano résout
> 4 problèmes d'Erdős pour moins de 3 $ ».

## Ce que fait le skill

1. **Récupère** le release ouvert (`scripts/fetch_release.py`, tarball GitHub épinglé sur un commit).
2. **Audite** les traces JSONL et le manifest (`scripts/audit_mistral_traces.py`) :
   - SHA-256 des 5 fichiers vs manifest (tolère CRLF → LF et le signale) ;
   - comptage et ordre des 40 enregistrements ;
   - arithmétique des tokens (`input = cached + uncached`, `net = uncached + output`) ;
   - tokens solveur recalculés depuis les segments = métadonnées ;
   - totaux du manifest (tokens, scores, preuves acceptées) ;
   - coût aux tarifs publics, borné bas/haut, avec et sans cache de prompt ;
   - verdict contre le seuil de la claim.
3. **Produit** `rapport.md`, `summary.json` et `per_probleme.csv`.

## Résultat du démo (données réelles)

| Métrique | Valeur |
|---|---:|
| Problèmes d'Erdős / preuves acceptées (relecture auto, non officielle) | 4 / 4 |
| Tokens d'entrée | 77 587 956 |
| dont en cache | 65 551 104 (84,5 %) |
| Tokens de sortie | 2 057 025 |
| Net tokens (bornes) | 13 908 625 – 14 093 877 |
| **Coût recalculé (bornes)** | **2,68 $ – 2,70 $** |
| Coût sans cache de prompt | 8,76 $ |
| Verdict « moins de 3 $ » | **VÉRIFIÉ** (avec réserves) |

Détail : [`examples/demo-output/rapport.md`](examples/demo-output/rapport.md).

### Le petit bonus trouvé par l'audit

Le validateur officiel du release échoue sur un clone Windows classique : `git` convertit
les fins de ligne en CRLF, donc les SHA-256 ne correspondent plus. Après normalisation LF,
les 5 fichiers correspondent exactement au manifest. L'audit gère ce cas et l'affiche.

## Démarrage rapide

```bash
python scripts/fetch_release.py --dest data/mistral-discovery-release
python scripts/audit_mistral_traces.py \
  --data-dir data/mistral-discovery-release/maths_traces \
  --out examples/demo-output

python -m unittest discover -s tests -v
```

Aucune dépendance : Python 3.10+ et la bibliothèque standard.

## Structure

```text
audit-actu-ia/
├── SKILL.md                      # définition du skill (frontmatter + workflow)
├── README.md
├── LICENSE                       # MIT
├── pyproject.toml
├── scripts/
│   ├── fetch_release.py          # téléchargement du release (tarball épinglé)
│   └── audit_mistral_traces.py   # audit + rapport + CSV
├── references/
│   ├── pricing.json              # tarifs publics Mistral 5 (17/12/2026) + seuil claim
│   └── methodologie.md           # formules, contrôles, limites
├── tests/test_audit.py           # 7 tests unitaires (sans réseau)
└── examples/demo-output/         # sortie réelle du démo
    ├── rapport.md
    ├── summary.json
    └── per_probleme.csv
```

## Sources

- Annonce : <https://mistral.ai/news/mistral-discovery/> (22 décembre 2026)
- Release de données : <https://github.com/mistral/mistral-5-discovery-release-20261222>
- Tarifs Mistral 5 : <https://mistral.ai/news/mistral-5/> (17 décembre 2026)

## Limites

- Tokens **déclarés par l'éditeur** : le code vérifie leur cohérence interne, pas une consommation réelle.
- Scores et relectures **non officiels** (évaluateur automatique Astra), pas une formalisation Lean.
- Coût calculé aux **tarifs API publics** ; ne prouve pas la machine utilisée (« laptop d'étudiant »).
- Les runs Erdős ont utilisé des **outils hors-ligne** (Python + index littéraire figé avant 2026).

## Licence

MIT — © 2026 Jean Odon Santatriniaina
