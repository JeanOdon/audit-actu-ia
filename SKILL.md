---
name: audit-actu-ia
description: Audite une actualité IA en code à partir de données ouvertes (traces JSONL, manifest, checksums), recalcule les chiffres clés (tokens, coûts, scores) et produit un verdict reproductible. Utiliser quand une annonce IA avance un chiffre vérifiable (coût, tokens, benchmark) ou quand il faut une preuve de test en code pour un contenu (post, carrousel, Short).
---

# Audit d'actu IA (preuve en code)

Transformer une annonce IA en **audit reproductible** : on récupère les données ouvertes
publiées avec l'annonce, on vérifie leur intégrité, on recalcule les chiffres clés
(tokens, coût, scores) et on écrit un verdict honnête — avec ce que le code confirme
et ce qu'il ne peut pas confirmer.

Implémentation de référence : audit du release `maths_traces` de **Mistral Discovery**
(22 décembre 2026) — « Mistral 5 Nano résout 4 problèmes d'Erdős pour moins de 3 $ ».

## Quand utiliser ce skill

- Une actu IA affirme un chiffre vérifiable : coût d'inférence, nombre de tokens,
  score de benchmark, nombre de preuves acceptées.
- Il faut une **preuve de test en code** avant de publier un contenu (post Reddit,
  carrousel, Short, article).
- Il faut distinguer ce qui est **vérifié par le code** de ce qui reste déclaratif
  (métadonnées de l'éditeur, évaluations automatiques non officielles).

## Prérequis

- Python 3.10+ (bibliothèque standard uniquement, zéro dépendance).
- Accès réseau pour télécharger le release (ou copie locale du dossier `maths_traces/`).

## Démarrage rapide

```bash
# 1. Récupérer les données ouvertes (tarball GitHub, fins de ligne LF préservées)
python scripts/fetch_release.py --dest data/mistral-discovery-release

# 2. Lancer l'audit
python scripts/audit_mistral_traces.py \
  --data-dir data/mistral-discovery-release/maths_traces \
  --out examples/demo-output

# 3. Tests
python -m unittest discover -s tests -v
```

## Workflow

1. **Cadrer la claim.** Noter la phrase exacte de l'annonce, sa source, sa date,
   et le chiffre à vérifier (ex. « moins de 3 $ »).
2. **Récupérer les preuves.** Télécharger le release ouvert avec `fetch_release.py`.
   Ne jamais committer les données téléchargées (`data/` est ignoré).
3. **Auditer.** `audit_mistral_traces.py` vérifie :
   - SHA-256 des 5 fichiers vs `manifest.json` (tolère CRLF → LF et le signale) ;
   - nombre d'enregistrements et ordre des problèmes ;
   - arithmétique des tokens par enregistrement (`input = cached + uncached`,
     `net = uncached + output`) ;
   - tokens des tours solveur recalculés depuis `segments` = `solver_output_tokens` ;
   - totaux du manifest (tokens, scores, preuves acceptées) ;
   - **coût** aux tarifs publics (config `references/pricing.json`), borne basse et
     borne haute, avec et sans cache de prompt ;
   - verdict vs seuil de la claim.
4. **Lire le verdict.** `examples/demo-output/rapport.md` + `summary.json` +
   `per_probleme.csv`. Toujours reporter les limites (voir ci-dessous).
5. **Transformer en contenu.** Les chiffres vérifiés deviennent l'accroche ; les
   limites deviennent la crédibilité (ce que le code ne prouve pas).

## Sorties

| Fichier | Contenu |
|---|---|
| `summary.json` | Résultat machine complet (intégrité, checks, claims, coûts) |
| `rapport.md` | Rapport lisible en français, prêt à citer |
| `per_probleme.csv` | Une ligne par problème : verdict, score, tokens, coût |

## Limites à toujours énoncer

- Les tokens sont **déclarés par l'éditeur** dans le release ; le code vérifie leur
  cohérence interne, il ne mesure pas une consommation réelle.
- Les scores et relectures de preuves sont **non officiels** (évaluateur automatique
  Astra), pas des notes IMO/MAA officielles, pas une formalisation Lean.
- Le coût est calculé aux **tarifs API publics** du 17 décembre 2026 ; il ne prouve
  pas la machine utilisée (« laptop d'étudiant » non vérifiable depuis les traces).
- Sans cache de prompt, le coût serait bien supérieur : le calcul le montre.

## Garde-fous éditoriaux

- Ne pas transformer « vérifié » en « officiel » : préciser « recalculé à partir des
  données publiées ».
- Citer la source, la date et le lien du release dans chaque contenu.
- Si un check échoue, le montrer au lieu de le masquer : c'est l'actu.
