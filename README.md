# BrowseComp Audit (2026): metadata-only release v1.0.1

I audited a two-stratum sample of BrowseComp (`N = 1,266`, `n = 100`: `60` probability-sampled and `40` targeted items). This release contains 57 classification records and a hash-keyed overlay. It does not distribute benchmark wording, paraphrases, answers, entities or source clues. It is part of the [Open Empirical Errata Ledger](https://simoneresearch.com/errata/browsecomp/).

## Correction in v1.0.1

The v1.0.0 export contained prompt paraphrases and item-specific clues despite its canary-safe description. I replaced the free-form summaries, rule descriptions and topic labels with fixed category descriptions and metadata. The row identifiers, hashes, classifications, overlay and numerical estimates are unchanged. This is a packaging correction, not a new audit or independent reproduction. Previously downloaded copies and external caches are outside this repository's control.

## Recorded findings

- Estimated population any-defect rate: `51.9%` (95% CI `39.1%` to `64.7%`).
- Estimated substantive defect rate: `50.2%` (95% CI `37.4%` to `62.9%`).
- Exported records: `57` (`54` substantive and `3` exact-match-hygiene-only).
- `43 / 100` audited items were classified as `VERIFIED_VALID` and excluded.

These estimates come from the original audit; the targeted stratum is not a population probability sample. Public records support integrity and classification inspection. They withhold the item text needed to reproduce the source-level judgments.

## Check the release

```bash
python scripts/check_public_export.py
sha256sum -c SHA256SUMS.txt
git clone --branch v1.1.1 https://github.com/thisisntjon/ssr-verify ../ssr-verify
PYTHONPATH=../ssr-verify/src python -m ssr_verify check .
```

The export guard checks a strict metadata and fixed-prose boundary. The verifier checks schema and file integrity; neither check independently re-audits the benchmark.

## Credits and license

Jonathan Simone directed the AI-assisted audit and export work. BrowseComp is upstream work from OpenAI; see [simple-evals](https://github.com/openai/simple-evals). The audit records are CC-BY-4.0; code is MIT. See `LICENSE`, `LICENSE-CODE.txt`, `CITATION.cff` and `AI_COLOPHON.md`.
