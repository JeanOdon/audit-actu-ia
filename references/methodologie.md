# Méthodologie d'audit

## 1. Cadrer la claim

Exemple (Mistral Discovery, 22/12/2026) :

> « Mistral 5 Nano a produit quatre solutions à des problèmes d'Erdős sur le laptop
> d'un étudiant pour moins de 3 $. » — mistral.ai/news/mistral-discovery/

Ce qui est chiffrable et testable en code :

| Élément de la claim | Testable ? | Comment |
|---|---|---|
| 4 problèmes d'Erdős | oui | 4 enregistrements dans `data/erdos/*.jsonl` |
| solutions acceptées | oui (métadonnée) | `evaluation.proof_review_status == "accepted"` |
| moins de 3 $ | oui | tokens du release × tarifs publics |
| laptop d'étudiant | non | aucune trace matérielle dans le release |

## 2. Intégrité des données

Pour chaque fichier listé dans `manifest.json` :

- SHA-256 des octets bruts comparé au manifest ;
- si échec, SHA-256 après normalisation `CRLF → LF` (clone Windows) ;
- taille en octets, nombre d'enregistrements, ordre des problèmes.

## 3. Cohérence interne des tokens

Pour chaque enregistrement :

```text
uncached_input_tokens = input_tokens - cached_input_tokens
net_tokens            = uncached_input_tokens + output_tokens
```

Et pour les tours solveur, recalcul depuis `model_output.segments` :

```text
sum(assistant.usage.completion_tokens)  == usage.solver_output_tokens
sum(assistant.usage.reasoning_tokens)   == usage.solver_reasoning_tokens
nb(assistant messages)                  == model_output.num_solver_turns
```

Puis comparaison des sommes par fichier avec `usage_summary` et `evaluation_summary`
du manifest (net tokens, output tokens, score, preuves acceptées, provenance).

## 4. Coût

Tarifs publics Mistral 5 au 17/12/2026 (USD / million de tokens) :

| Modèle | Entrée | Entrée en cache | Sortie |
|---|---:|---:|---:|
| Mistral 5 Nano | 0,105 | 0,0125 | 0,30 |
| Mistral 5 Flash | 0,21 | 0,025 | 0,60 |

Formule :

```text
cout = ( (input - cached) * prix_entree
       + cached           * prix_cache
       + output           * prix_sortie ) / 1_000_000
```

Bornes :

- **borne haute** : les tokens sans télémétrie de cache sont comptés comme non cachés ;
- **borne basse** : ces mêmes tokens sont supposés entièrement cachés.

Tests complémentaires :

- `cout_sans_cache` : tous les tokens d'entrée au tarif plein (montre le poids du cache) ;
- `cout_par_probleme` : somme par problème pour voir la distribution.

## 5. Verdict

- `VERIFIED` : borne haute < seuil de la claim.
- `REFUTED` : borne basse ≥ seuil.
- Sinon : zone d'incertitude à expliquer dans le contenu.

Toujours accompagner d'une mention des limites (voir `SKILL.md`).

## 6. Adapter le skill à une autre actu

1. Copier ce dossier, remplacer `scripts/audit_mistral_traces.py` par un auditeur du
   nouveau jeu de données (mêmes étapes : intégrité → cohérence → recalcul → verdict).
2. Mettre à jour `references/pricing.json` (source + date des tarifs + seuil).
3. Ajouter un test avec une fixture synthétique (comme `tests/test_audit.py`).
4. Écrire le rapport en séparant bien « ce que le code confirme » de « ce qu'il ne prouve pas ».
