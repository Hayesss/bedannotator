---
name: peakachu-hic-analysis
description: Plan and execute Peakachu-based Hi-C or Micro-C chromatin loop analysis workflows. Use when Codex needs to work with .cool or .hic contact maps, BEDPE training sets, Peakachu model training, score_chromosome or score_genome loop scoring, depth-based pretrained model selection, pooling predicted loops, or documentation for Hi-C loop calling and Peakachu pipelines.
---

# Peakachu Hi-C Analysis

## Overview

Use this skill to guide Peakachu workflows for chromatin loop calling from Hi-C or Micro-C contact maps.
Prefer concise execution plans, verify file formats early, and keep the workflow aligned with the user's actual data, resolution, and compute constraints.

## Quick Start

1. Identify the user's goal:
   - train chromosome-wise RandomForest models from a BEDPE positive set
   - score one chromosome with an existing model
   - score the whole genome with chromosome-specific models
   - choose a pretrained model by sequencing depth
   - pool pixel scores into non-redundant loop calls
2. Confirm required inputs before proposing commands:
   - contact map format: `.cool` or `.hic`
   - resolution in base pairs
   - normalization weight column or whether raw counts are intended
   - training BEDPE, pretrained model files, or both
   - output directory and desired probability threshold
3. Use the command templates in [references/peakachu-command-recipes.md](references/peakachu-command-recipes.md).
4. Use [references/peakachu-workflow.md](references/peakachu-workflow.md) when you need decision support, interpretation guidance, or failure-mode checks.

## Workflow Decision Tree

- If the user has a BEDPE positive set and wants a custom model, train first and then score.
- If the user lacks a positive set and wants standard loop calling, estimate sequencing depth and choose a pretrained model.
- If the user only wants a quick sanity check on one chromosome, use `score_chromosome`.
- If the user needs a production run across chromosomes, use `score_genome` followed by `pool`.
- If the user is unsure about thresholding or loop count inflation, start from pooled output and document the threshold used.

## Required Inputs

- Contact matrix:
  - accept `.cool` or `.hic`
  - record the exact resolution used for every command
- Optional normalization:
  - use the Cooler weight column when available
  - set the weight name to `raw` only when the user explicitly wants raw counts
- Positive training set:
  - expect BEDPE format for `train`
  - note the biological assay source if known, because it affects model interpretation
- Models:
  - chromosome-specific `.pkl` models for `score_chromosome`
  - a directory of chromosome models for genome-scale scoring
- Outputs:
  - score files are per-pixel BEDPE-like outputs with probabilities
  - pooled loop calls are the preferred deliverable for downstream review and visualization

## Execution Rules

- Always restate assumptions about format, resolution, and normalization before running commands.
- Prefer `peakachu -h` or subcommand `-h` when the environment may differ from the reference workflow.
- Keep chromosome labels consistent with the contact map naming scheme such as `chr1` versus `1`.
- Treat model-training output as chromosome-specific and explain that each chromosome model is trained using all other chromosomes to reduce overfitting.
- Recommend `pool` after scoring unless the user explicitly wants raw per-pixel probabilities.
- When reporting results, include:
  - resolution
  - score threshold or pooling threshold
  - model source, custom-trained or pretrained
  - contact map format and normalization choice

## Common Tasks

### Train from BEDPE positives

Use this when the user has orthogonal interaction data such as HiChIP or ChIA-PET and wants a custom model.
Read [references/peakachu-command-recipes.md](references/peakachu-command-recipes.md) and fill in the training template.

### Score one chromosome

Use this for quick validation, debugging, or targeted re-analysis.
Ask for the chromosome label and matching model file first.

### Score the genome

Use this when the user has a full model directory or a standard genome-wide workflow.
Prefer an explicit output directory and document how pooled loops were derived from the score output.

### Choose a pretrained model

Use this when the user lacks training BEDPE input.
Estimate total intra-chromosomal contacts and match them to the nearest pretrained model tier described in [references/peakachu-workflow.md](references/peakachu-workflow.md).

## Pitfalls To Check

- Mismatched resolution between the contact map and model.
- Missing or incorrect Cooler weight column name.
- BEDPE coordinates built for a different genome assembly than the contact map.
- Using a chromosome model on the wrong chromosome.
- Treating raw score output as final loops without pooling or threshold review.
- Assuming pretrained models generalize without noting assay type, sequencing depth, and species constraints.

## Resources

### references/
- [references/peakachu-workflow.md](references/peakachu-workflow.md): workflow choices, input validation, model-selection notes, and interpretation guidance.
- [references/peakachu-command-recipes.md](references/peakachu-command-recipes.md): command templates for installation help, training, scoring, pooling, and reporting.

## Output Style

Produce compact, reproducible instructions.
When generating a run plan or report, prefer this structure:

1. Goal and inputs
2. Exact commands with placeholders resolved
3. Expected outputs
4. Validation checks
5. Risks or assumptions
