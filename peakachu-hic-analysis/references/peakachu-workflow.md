# Peakachu Workflow Notes

## Scope

Use this reference when planning or reviewing a Peakachu-based loop-calling workflow for Hi-C or Micro-C data.
Peakachu supports `.cool` and `.hic` contact maps, trains chromosome-wise RandomForest models, scores candidate pixels, and pools high-scoring pixels into non-redundant loop calls.

## Core Workflow

1. Confirm the contact map format and resolution.
2. Decide whether to train a custom model or use a pretrained one.
3. Score candidate pixels on one chromosome or the whole genome.
4. Pool high-probability pixels into final loop calls.
5. Summarize results with thresholds, resolution, and model provenance.

## Inputs Checklist

- Contact map path and format: `.cool` or `.hic`
- Resolution in bp, for example `5000`, `10000`, or `25000`
- Weight column name for Cooler, or explicit decision to use raw counts
- Genome assembly and chromosome naming convention
- BEDPE positive training set if training a new model
- Total intra-chromosomal contacts if selecting a pretrained model by depth

## Command Families

- `peakachu train`
  - Train one model per chromosome.
  - The reference Peakachu workflow trains each chromosome model using interactions from all other chromosomes to reduce overfitting.
- `peakachu score_chromosome`
  - Score one chromosome against one model file.
  - Useful for debugging or targeted analyses.
- `peakachu score_genome`
  - Score the genome using chromosome-specific models.
  - Use this for routine production analyses.
- `peakachu depth`
  - Estimate total intra-chromosomal contacts and help map a sample to a pretrained model tier.
- `peakachu pool`
  - Collapse scored pixels into centroid loop calls.
  - Prefer this for the final deliverable unless the user explicitly wants raw scores.

## Model Strategy

### Custom training

Choose custom training when the user has a BEDPE positive set derived from orthogonal evidence such as HiChIP, ChIA-PET, or a curated loop set.
This is the best fit when the species, cell type, assay, or resolution is specialized enough that generic pretrained models may drift.

### Pretrained models

Choose pretrained models when the user needs standard loop calling and does not have a BEDPE positive set.
Peakachu documents pretrained models stratified by approximate total intra-chromosomal read depth and by resolution tiers such as 5 kb, 10 kb, and 25 kb.
Match the sample to the nearest available depth tier and keep that approximation explicit in the report.

## Thresholding Guidance

- Start from the tool defaults unless the user provides a validated threshold.
- `score_*` commands produce per-pixel probabilities.
- `pool` should be used to derive non-redundant loops.
- If the user wants higher specificity, raise the probability threshold.
- If the user wants higher sensitivity, test a lower threshold and report the tradeoff.

## Common Failure Modes

- Resolution mismatch between data and model.
- Genome assembly mismatch between BEDPE anchors and contact map bins.
- Missing Cooler weight column or using `raw` unintentionally.
- Chromosome naming mismatch, such as `chr2` versus `2`.
- Interpreting score files as final loops without pooling.
- Assuming pretrained models are assay-agnostic.

## Recommended Reporting Fields

- Sample name
- Contact map path and format
- Resolution
- Normalization choice
- Model source and model path
- Scoring mode: chromosome or genome
- Probability threshold and pooling threshold
- Output file paths
- Major assumptions or caveats

## Source Basis

This reference is based on the public Peakachu project and its README:
- GitHub repository: https://github.com/tariks/peakachu
- PyPI package page: https://pypi.org/project/peakachu/
