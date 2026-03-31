# Peakachu Command Recipes

## Use Pattern

Replace placeholders before execution.
Prefer absolute paths in final runbooks.

## Environment Setup

```bash
conda config --add channels defaults
conda config --add channels bioconda
conda config --add channels conda-forge
mamba create -n peakachu cooler numba scikit-learn=1.1.2 joblib=1.1.0
mamba activate peakachu
pip install -U peakachu
peakachu -h
```

## Inspect Help

```bash
peakachu train -h
peakachu score_chromosome -h
peakachu score_genome -h
peakachu depth -h
peakachu pool -h
```

## Train Chromosome-Wise Models

```bash
peakachu train \
  -r <resolution_bp> \
  -p <contact_map.cool_or_hic> \
  --clr-weight-name <weight_column_or_raw> \
  -b <positives.bedpe> \
  -w <window_half_width_bins> \
  --nproc <num_workers> \
  -O <model_output_dir>
```

Notes:
- Default `width=5` corresponds to an `11 x 11` window in the reference README.
- The output directory should contain one model per chromosome.

## Score One Chromosome

```bash
peakachu score_chromosome \
  -r <resolution_bp> \
  -p <contact_map.cool_or_hic> \
  --clr-weight-name <weight_column_or_raw> \
  -C <chromosome_label> \
  -m <model.pkl> \
  -l <lower_distance_bins> \
  -u <upper_distance_bins> \
  --minimum-prob <min_probability> \
  -O <scores.bedpe>
```

## Score Whole Genome

```bash
peakachu score_genome \
  -r <resolution_bp> \
  -p <contact_map.cool_or_hic> \
  --clr-weight-name <weight_column_or_raw> \
  -d <model_dir> \
  -l <lower_distance_bins> \
  -u <upper_distance_bins> \
  --minimum-prob <min_probability> \
  -O <genome_scores.bedpe>
```

If local help shows different flag names for model-directory input, trust the installed CLI over this template and update the runbook accordingly.

## Estimate Read Depth For Pretrained Model Selection

```bash
peakachu depth \
  -p <contact_map.cool_or_hic> \
  -r <resolution_bp>
```

Use the reported intra-chromosomal contact depth to choose the nearest pretrained model tier documented by Peakachu.

## Pool Pixels Into Final Loops

```bash
peakachu pool \
  -r <resolution_bp> \
  -i <scores.bedpe> \
  -o <loops.bedpe> \
  -t <pooling_threshold>
```

## Example Reporting Snippet

```text
Input map: <sample.cool>
Resolution: <10000 bp>
Normalization: <weight>
Model source: <custom chr-wise models | pretrained 10 kb tier>
Scoring mode: <score_chromosome | score_genome>
Score output: <scores.bedpe>
Loop output: <loops.bedpe>
Probability threshold: <0.5>
Pooling threshold: <0.9>
```

## Source Basis

These templates are adapted from the public Peakachu documentation:
- https://github.com/tariks/peakachu
- https://pypi.org/project/peakachu/
