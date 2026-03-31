# BED Annotator Tauri Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Windows desktop BED annotation tool that loads a local BED file and a local GTF/GFF3 file, annotates each peak with the nearest gene and genomic region class, and ships as a double-clickable `.exe`.

**Architecture:** Use Tauri for the desktop shell, a web frontend for file selection and result preview, and Rust for all parsing, indexing, annotation, and export logic. The Rust backend owns the data model and annotation engine; the frontend is a thin orchestration layer over Tauri commands.

**Tech Stack:** Rust, Tauri v2, React + Vite + TypeScript, Serde, CSV/TSV export, custom BED/GTF/GFF3 parsers or lightweight parser crates, interval indexing in Rust.

---

## File Structure

**Create:**
- `bed-annotator/`
- `bed-annotator/package.json`
- `bed-annotator/vite.config.ts`
- `bed-annotator/tsconfig.json`
- `bed-annotator/src/main.tsx`
- `bed-annotator/src/App.tsx`
- `bed-annotator/src/styles.css`
- `bed-annotator/src/lib/types.ts`
- `bed-annotator/src/lib/api.ts`
- `bed-annotator/src/components/FilePicker.tsx`
- `bed-annotator/src/components/ParameterPanel.tsx`
- `bed-annotator/src/components/RunPanel.tsx`
- `bed-annotator/src/components/PreviewTable.tsx`
- `bed-annotator/src-tauri/Cargo.toml`
- `bed-annotator/src-tauri/tauri.conf.json`
- `bed-annotator/src-tauri/build.rs`
- `bed-annotator/src-tauri/capabilities/default.json`
- `bed-annotator/src-tauri/src/main.rs`
- `bed-annotator/src-tauri/src/lib.rs`
- `bed-annotator/src-tauri/src/commands/mod.rs`
- `bed-annotator/src-tauri/src/commands/annotate.rs`
- `bed-annotator/src-tauri/src/model/mod.rs`
- `bed-annotator/src-tauri/src/model/annotation.rs`
- `bed-annotator/src-tauri/src/model/genome.rs`
- `bed-annotator/src-tauri/src/model/peak.rs`
- `bed-annotator/src-tauri/src/parser/mod.rs`
- `bed-annotator/src-tauri/src/parser/bed.rs`
- `bed-annotator/src-tauri/src/parser/gtf.rs`
- `bed-annotator/src-tauri/src/parser/gff3.rs`
- `bed-annotator/src-tauri/src/index/mod.rs`
- `bed-annotator/src-tauri/src/index/chrom_bins.rs`
- `bed-annotator/src-tauri/src/annotator/mod.rs`
- `bed-annotator/src-tauri/src/annotator/classifier.rs`
- `bed-annotator/src-tauri/src/annotator/nearest_gene.rs`
- `bed-annotator/src-tauri/src/export/mod.rs`
- `bed-annotator/src-tauri/src/export/tsv.rs`
- `bed-annotator/src-tauri/src/error.rs`
- `bed-annotator/src-tauri/tests/parser_bed.rs`
- `bed-annotator/src-tauri/tests/parser_gtf_gff3.rs`
- `bed-annotator/src-tauri/tests/annotator_regions.rs`
- `bed-annotator/src-tauri/tests/annotator_nearest_gene.rs`
- `bed-annotator/src-tauri/tests/export_results.rs`
- `bed-annotator/examples/example.bed`
- `bed-annotator/examples/example.gtf`
- `bed-annotator/README.md`

**Responsibilities:**
- Frontend files own UX only: file selection, parameter editing, progress, preview, and export actions.
- `commands/` exposes Tauri commands and validates inputs crossing the frontend/backend boundary.
- `model/` defines stable internal types shared across parsing, annotation, and export.
- `parser/` converts BED, GTF, and GFF3 into internal structures with normalization.
- `index/` holds chromosome-aware lookup structures for fast overlap and nearest-neighbor queries.
- `annotator/` implements region classification and nearest-gene logic.
- `export/` writes the detailed annotation table and summary table.
- `tests/` covers parsing, classification precedence, nearest-gene distance, and exported outputs.

### Task 1: Bootstrap the Tauri Desktop App

**Files:**
- Create: `bed-annotator/package.json`
- Create: `bed-annotator/vite.config.ts`
- Create: `bed-annotator/src/main.tsx`
- Create: `bed-annotator/src/App.tsx`
- Create: `bed-annotator/src/styles.css`
- Create: `bed-annotator/src-tauri/Cargo.toml`
- Create: `bed-annotator/src-tauri/tauri.conf.json`
- Create: `bed-annotator/src-tauri/src/main.rs`
- Create: `bed-annotator/src-tauri/src/lib.rs`
- Create: `bed-annotator/README.md`

- [ ] **Step 1: Write the failing smoke test expectation for app startup**

```text
Expected UI on first launch:
- BED file picker is visible
- GTF/GFF3 file picker is visible
- Output directory picker is visible
- "Start Annotation" button is disabled until required inputs are set
```

- [ ] **Step 2: Initialize the Tauri + Vite project skeleton**

Run:

```powershell
npm create tauri-app@latest bed-annotator
```

Expected: a new `bed-annotator` project with `src-tauri` and frontend scaffolding.

- [ ] **Step 3: Replace the scaffold with the planned app shell**

```tsx
// bed-annotator/src/App.tsx
export default function App() {
  return (
    <main>
      <h1>BED Annotator</h1>
      <section>{/* file pickers */}</section>
      <section>{/* parameters */}</section>
      <section>{/* run and logs */}</section>
      <section>{/* preview */}</section>
    </main>
  );
}
```

- [ ] **Step 4: Start the desktop app and verify the shell renders**

Run:

```powershell
npm install
npm run tauri dev
```

Expected: the desktop window opens and shows the new shell instead of the default template.

- [ ] **Step 5: Commit bootstrap**

```powershell
git add bed-annotator
git commit -m "feat: bootstrap tauri bed annotator app"
```

### Task 2: Define the Core Rust Data Model

**Files:**
- Create: `bed-annotator/src-tauri/src/model/mod.rs`
- Create: `bed-annotator/src-tauri/src/model/annotation.rs`
- Create: `bed-annotator/src-tauri/src/model/genome.rs`
- Create: `bed-annotator/src-tauri/src/model/peak.rs`
- Create: `bed-annotator/src-tauri/src/error.rs`
- Test: `bed-annotator/src-tauri/tests/annotator_regions.rs`

- [ ] **Step 1: Write the failing model test for region precedence**

```rust
#[test]
fn promoter_has_priority_over_exon_and_intron_labels() {
    use bed_annotator_lib::model::annotation::RegionClass;
    let classes = vec![RegionClass::Intron, RegionClass::Exon, RegionClass::Promoter];
    assert_eq!(RegionClass::highest_priority(&classes), Some(RegionClass::Promoter));
}
```

- [ ] **Step 2: Run the test to verify it fails**

Run:

```powershell
cargo test promoter_has_priority_over_exon_and_intron_labels
```

Expected: FAIL because the types and helper do not exist yet.

- [ ] **Step 3: Implement the minimal shared model types**

```rust
// bed-annotator/src-tauri/src/model/annotation.rs
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord)]
pub enum RegionClass {
    Promoter,
    Exon,
    Intron,
    Intergenic,
}

impl RegionClass {
    pub fn highest_priority(values: &[RegionClass]) -> Option<RegionClass> {
        values.iter().copied().min()
    }
}
```

- [ ] **Step 4: Add the rest of the core structs**

```rust
pub struct Peak {
    pub chrom: String,
    pub start: u64,
    pub end: u64,
    pub name: Option<String>,
}

pub struct GeneRecord {
    pub gene_id: String,
    pub gene_name: Option<String>,
    pub chrom: String,
    pub start: u64,
    pub end: u64,
    pub strand: char,
    pub tss: u64,
    pub exons: Vec<(u64, u64)>,
}
```

- [ ] **Step 5: Run the test to verify the model passes**

Run:

```powershell
cargo test promoter_has_priority_over_exon_and_intron_labels
```

Expected: PASS.

- [ ] **Step 6: Commit the model layer**

```powershell
git add bed-annotator/src-tauri/src/model bed-annotator/src-tauri/src/error.rs bed-annotator/src-tauri/tests
git commit -m "feat: add core annotation data model"
```

### Task 3: Implement BED Parsing

**Files:**
- Create: `bed-annotator/src-tauri/src/parser/mod.rs`
- Create: `bed-annotator/src-tauri/src/parser/bed.rs`
- Test: `bed-annotator/src-tauri/tests/parser_bed.rs`
- Create: `bed-annotator/examples/example.bed`

- [ ] **Step 1: Write the failing BED parser test**

```rust
#[test]
fn parses_three_column_and_named_bed_rows() {
    let content = "chr1\t100\t200\tpeak_1\nchr1\t300\t450\n";
    let peaks = bed_annotator_lib::parser::bed::parse_bed(content.as_bytes()).unwrap();
    assert_eq!(peaks.len(), 2);
    assert_eq!(peaks[0].name.as_deref(), Some("peak_1"));
    assert_eq!(peaks[1].start, 300);
}
```

- [ ] **Step 2: Run the parser test to verify it fails**

Run:

```powershell
cargo test parses_three_column_and_named_bed_rows
```

Expected: FAIL because the parser module is missing.

- [ ] **Step 3: Implement a strict but practical BED parser**

```rust
pub fn parse_bed<R: std::io::BufRead>(reader: R) -> Result<Vec<Peak>, AppError> {
    let mut peaks = Vec::new();
    for (line_no, line) in reader.lines().enumerate() {
        let line = line?;
        if line.trim().is_empty() || line.starts_with('#') {
            continue;
        }
        let cols: Vec<_> = line.split('\t').collect();
        if cols.len() < 3 {
            return Err(AppError::parse(format!("BED line {} has fewer than 3 columns", line_no + 1)));
        }
        peaks.push(Peak {
            chrom: cols[0].to_string(),
            start: cols[1].parse()?,
            end: cols[2].parse()?,
            name: cols.get(3).map(|v| (*v).to_string()),
        });
    }
    Ok(peaks)
}
```

- [ ] **Step 4: Add validation for invalid intervals**

```rust
if start >= end {
    return Err(AppError::parse(format!("BED line {} has start >= end", line_no + 1)));
}
```

- [ ] **Step 5: Run BED parser tests**

Run:

```powershell
cargo test parser_bed
```

Expected: PASS.

- [ ] **Step 6: Commit BED parsing**

```powershell
git add bed-annotator/src-tauri/src/parser bed-annotator/src-tauri/tests/parser_bed.rs bed-annotator/examples/example.bed
git commit -m "feat: add bed parser"
```

### Task 4: Implement GTF and GFF3 Parsing With Gene/Exon Normalization

**Files:**
- Create: `bed-annotator/src-tauri/src/parser/gtf.rs`
- Create: `bed-annotator/src-tauri/src/parser/gff3.rs`
- Test: `bed-annotator/src-tauri/tests/parser_gtf_gff3.rs`
- Create: `bed-annotator/examples/example.gtf`

- [ ] **Step 1: Write the failing GTF parser test**

```rust
#[test]
fn parses_gene_and_exon_features_from_gtf() {
    let content = "chr1\tsrc\tgene\t100\t500\t.\t+\t.\tgene_id \"g1\"; gene_name \"GeneA\";\n\
chr1\tsrc\texon\t100\t150\t.\t+\t.\tgene_id \"g1\"; gene_name \"GeneA\";\n";
    let genes = bed_annotator_lib::parser::gtf::parse_gtf(content.as_bytes()).unwrap();
    assert_eq!(genes.len(), 1);
    assert_eq!(genes[0].gene_id, "g1");
    assert_eq!(genes[0].tss, 100);
    assert_eq!(genes[0].exons.len(), 1);
}
```

- [ ] **Step 2: Write the failing GFF3 parser test**

```rust
#[test]
fn parses_gene_and_exon_features_from_gff3() {
    let content = "chr1\tsrc\tgene\t100\t500\t.\t-\t.\tID=g1;Name=GeneA\n\
chr1\tsrc\texon\t420\t500\t.\t-\t.\tParent=g1\n";
    let genes = bed_annotator_lib::parser::gff3::parse_gff3(content.as_bytes()).unwrap();
    assert_eq!(genes.len(), 1);
    assert_eq!(genes[0].gene_id, "g1");
    assert_eq!(genes[0].tss, 500);
}
```

- [ ] **Step 3: Run the parser tests to verify they fail**

Run:

```powershell
cargo test parser_gtf_gff3
```

Expected: FAIL because the parsers do not exist yet.

- [ ] **Step 4: Implement normalized gene loading for GTF**

```rust
// Parse rows, collect gene features by gene_id, then attach exon intervals
// gene_id and gene_name come from the attributes field
```

- [ ] **Step 5: Implement normalized gene loading for GFF3**

```rust
// Parse ID/Name for gene records and Parent for exon records
// Map exons back to the owning gene ID
```

- [ ] **Step 6: Normalize coordinates and TSS**

```rust
let tss = if strand == '-' { end } else { start };
```

- [ ] **Step 7: Run parser tests**

Run:

```powershell
cargo test parser_gtf_gff3
```

Expected: PASS.

- [ ] **Step 8: Commit annotation-file parsing**

```powershell
git add bed-annotator/src-tauri/src/parser bed-annotator/src-tauri/tests/parser_gtf_gff3.rs bed-annotator/examples/example.gtf
git commit -m "feat: add gtf and gff3 parsers"
```

### Task 5: Build Chromosome-Aware Lookup Indexes

**Files:**
- Create: `bed-annotator/src-tauri/src/index/mod.rs`
- Create: `bed-annotator/src-tauri/src/index/chrom_bins.rs`
- Modify: `bed-annotator/src-tauri/src/model/genome.rs`
- Test: `bed-annotator/src-tauri/tests/annotator_nearest_gene.rs`

- [ ] **Step 1: Write the failing nearest-gene lookup test**

```rust
#[test]
fn finds_nearest_gene_by_absolute_tss_distance() {
    let genome = build_test_genome();
    let peak = build_peak("chr1", 610, 620);
    let hit = genome.nearest_gene(&peak).unwrap();
    assert_eq!(hit.gene_id, "g2");
    assert_eq!(hit.distance_to_tss, 10);
}
```

- [ ] **Step 2: Run the test to verify it fails**

Run:

```powershell
cargo test finds_nearest_gene_by_absolute_tss_distance
```

Expected: FAIL because no index exists yet.

- [ ] **Step 3: Implement per-chromosome sorted gene storage**

```rust
pub struct GenomeIndex {
    pub genes_by_chrom: HashMap<String, Vec<GeneRecord>>,
}
```

- [ ] **Step 4: Implement nearest-gene search over sorted TSS positions**

```rust
// Use binary search on per-chromosome genes sorted by TSS
// Compare candidate neighbors on both sides of the insertion point
```

- [ ] **Step 5: Add overlap helpers for gene spans and exon spans**

```rust
pub fn overlapping_genes(&self, chrom: &str, start: u64, end: u64) -> Vec<&GeneRecord> { /* ... */ }
```

- [ ] **Step 6: Run lookup tests**

Run:

```powershell
cargo test annotator_nearest_gene
```

Expected: PASS.

- [ ] **Step 7: Commit indexing**

```powershell
git add bed-annotator/src-tauri/src/index bed-annotator/src-tauri/src/model/genome.rs bed-annotator/src-tauri/tests/annotator_nearest_gene.rs
git commit -m "feat: add chromosome-aware genome index"
```

### Task 6: Implement Region Classification Logic

**Files:**
- Create: `bed-annotator/src-tauri/src/annotator/mod.rs`
- Create: `bed-annotator/src-tauri/src/annotator/classifier.rs`
- Create: `bed-annotator/src-tauri/src/annotator/nearest_gene.rs`
- Test: `bed-annotator/src-tauri/tests/annotator_regions.rs`

- [ ] **Step 1: Write failing classification tests**

```rust
#[test]
fn classifies_promoter_before_other_gene_body_labels() {
    let result = classify_peak(&build_peak("chr1", 90, 120), &build_test_genome(), -2000, 500);
    assert_eq!(result.region_class, RegionClass::Promoter);
}

#[test]
fn classifies_exon_when_peak_overlaps_exon_outside_promoter() {
    let result = classify_peak(&build_peak("chr1", 300, 320), &build_test_genome(), -50, 20);
    assert_eq!(result.region_class, RegionClass::Exon);
}

#[test]
fn classifies_intron_when_peak_is_inside_gene_but_not_exon() {
    let result = classify_peak(&build_peak("chr1", 360, 380), &build_test_genome(), -50, 20);
    assert_eq!(result.region_class, RegionClass::Intron);
}

#[test]
fn classifies_intergenic_when_peak_hits_no_gene() {
    let result = classify_peak(&build_peak("chr1", 5000, 5100), &build_test_genome(), -2000, 500);
    assert_eq!(result.region_class, RegionClass::Intergenic);
}
```

- [ ] **Step 2: Run the tests to verify they fail**

Run:

```powershell
cargo test annotator_regions
```

Expected: FAIL because the classifier is missing.

- [ ] **Step 3: Implement promoter window evaluation relative to TSS**

```rust
fn overlaps_promoter(peak: &Peak, gene: &GeneRecord, upstream: i64, downstream: i64) -> bool {
    // Convert strand-aware TSS window to genomic coordinates and test overlap
}
```

- [ ] **Step 4: Implement exon and intron classification**

```rust
// Exon if the peak overlaps any exon interval
// Intron if the peak overlaps gene span but no exon interval
```

- [ ] **Step 5: Apply precedence and attach nearest-gene metadata**

```rust
// Precedence: Promoter > Exon > Intron > Intergenic
// Always compute the nearest gene and distance to TSS
```

- [ ] **Step 6: Run classifier tests**

Run:

```powershell
cargo test annotator_regions
```

Expected: PASS.

- [ ] **Step 7: Commit the annotation engine**

```powershell
git add bed-annotator/src-tauri/src/annotator bed-annotator/src-tauri/tests/annotator_regions.rs
git commit -m "feat: implement region classification engine"
```

### Task 7: Export Detailed Results and Summary Statistics

**Files:**
- Create: `bed-annotator/src-tauri/src/export/mod.rs`
- Create: `bed-annotator/src-tauri/src/export/tsv.rs`
- Test: `bed-annotator/src-tauri/tests/export_results.rs`

- [ ] **Step 1: Write the failing export test**

```rust
#[test]
fn writes_annotation_and_summary_tables() {
    let run = build_completed_annotation_run();
    let dir = tempfile::tempdir().unwrap();
    bed_annotator_lib::export::tsv::write_outputs(dir.path(), &run).unwrap();
    assert!(dir.path().join("annotations.tsv").exists());
    assert!(dir.path().join("summary.tsv").exists());
}
```

- [ ] **Step 2: Run the export test to verify it fails**

Run:

```powershell
cargo test writes_annotation_and_summary_tables
```

Expected: FAIL because the exporter does not exist yet.

- [ ] **Step 3: Implement the detailed result table**

```text
Columns:
chrom, start, end, peak_name, region_class, nearest_gene_id, nearest_gene_name,
nearest_gene_strand, distance_to_tss, overlapping_gene_count
```

- [ ] **Step 4: Implement the summary table**

```text
Columns:
region_class, peak_count, fraction
```

- [ ] **Step 5: Run export tests**

Run:

```powershell
cargo test export_results
```

Expected: PASS.

- [ ] **Step 6: Commit exporting**

```powershell
git add bed-annotator/src-tauri/src/export bed-annotator/src-tauri/tests/export_results.rs
git commit -m "feat: export annotation and summary tables"
```

### Task 8: Expose Annotation as Tauri Commands

**Files:**
- Create: `bed-annotator/src-tauri/src/commands/mod.rs`
- Create: `bed-annotator/src-tauri/src/commands/annotate.rs`
- Modify: `bed-annotator/src-tauri/src/lib.rs`
- Modify: `bed-annotator/src-tauri/src/main.rs`

- [ ] **Step 1: Write the failing command contract**

```rust
// Expected command inputs:
// - bed_path
// - annotation_path
// - output_dir
// - promoter_upstream
// - promoter_downstream
//
// Expected response:
// - preview rows
// - summary counts
// - output file paths
// - user-facing log lines
```

- [ ] **Step 2: Implement a single end-to-end annotate command**

```rust
#[tauri::command]
pub fn run_annotation(request: AnnotationRequest) -> Result<AnnotationResponse, String> {
    // validate paths -> parse files -> build index -> annotate peaks -> export outputs -> return preview
}
```

- [ ] **Step 3: Register the command with Tauri**

```rust
tauri::Builder::default()
    .invoke_handler(tauri::generate_handler![commands::annotate::run_annotation])
```

- [ ] **Step 4: Run backend tests**

Run:

```powershell
cargo test
```

Expected: PASS.

- [ ] **Step 5: Commit Tauri command integration**

```powershell
git add bed-annotator/src-tauri/src/commands bed-annotator/src-tauri/src/lib.rs bed-annotator/src-tauri/src/main.rs
git commit -m "feat: expose annotation engine through tauri commands"
```

### Task 9: Build the Desktop GUI

**Files:**
- Create: `bed-annotator/src/lib/types.ts`
- Create: `bed-annotator/src/lib/api.ts`
- Create: `bed-annotator/src/components/FilePicker.tsx`
- Create: `bed-annotator/src/components/ParameterPanel.tsx`
- Create: `bed-annotator/src/components/RunPanel.tsx`
- Create: `bed-annotator/src/components/PreviewTable.tsx`
- Modify: `bed-annotator/src/App.tsx`
- Modify: `bed-annotator/src/styles.css`

- [ ] **Step 1: Write the failing UI checklist**

```text
User flow:
1. Pick a BED file
2. Pick a GTF/GFF3 file
3. Pick an output directory
4. Adjust promoter window
5. Click Start Annotation
6. See progress, preview rows, summary counts, and output paths
```

- [ ] **Step 2: Implement the frontend API wrapper**

```ts
export async function runAnnotation(request: AnnotationRequest): Promise<AnnotationResponse> {
  return invoke("run_annotation", { request });
}
```

- [ ] **Step 3: Implement the file pickers and parameter form**

```tsx
<FilePicker label="BED File" />
<FilePicker label="GTF/GFF3 File" />
<FilePicker label="Output Folder" directory />
<ParameterPanel upstream={2000} downstream={500} />
```

- [ ] **Step 4: Implement the run state and preview rendering**

```tsx
<RunPanel onRun={handleRun} isRunning={isRunning} logs={logs} />
<PreviewTable rows={previewRows} />
```

- [ ] **Step 5: Manually verify the UI against example data**

Run:

```powershell
npm run tauri dev
```

Expected: selecting the example files produces preview rows and summary output without opening a terminal.

- [ ] **Step 6: Commit the GUI**

```powershell
git add bed-annotator/src
git commit -m "feat: add desktop gui for annotation workflow"
```

### Task 10: Package a Windows `.exe` and Document Usage

**Files:**
- Modify: `bed-annotator/src-tauri/tauri.conf.json`
- Modify: `bed-annotator/README.md`
- Modify: `bed-annotator/examples/example.bed`
- Modify: `bed-annotator/examples/example.gtf`

- [ ] **Step 1: Add Windows bundle metadata**

```json
{
  "bundle": {
    "active": true,
    "targets": "all",
    "windows": {
      "digestAlgorithm": "sha256"
    }
  }
}
```

- [ ] **Step 2: Build the production `.exe`**

Run:

```powershell
npm run tauri build
```

Expected: Windows artifacts appear under `bed-annotator/src-tauri/target/release/bundle/`.

- [ ] **Step 3: Smoke-test the built executable**

Run:

```powershell
Start-Process ".\src-tauri\target\release\bed-annotator.exe"
```

Expected: the packaged app opens, accepts the example files, and writes output tables.

- [ ] **Step 4: Document usage and known limitations**

```markdown
- Supported inputs: BED, GTF, GFF3
- Default promoter window: -2000/+500 from TSS
- Output files: annotations.tsv, summary.tsv
- Current scope: one BED file per run
```

- [ ] **Step 5: Commit packaging docs**

```powershell
git add bed-annotator/src-tauri/tauri.conf.json bed-annotator/README.md bed-annotator/examples
git commit -m "docs: add windows packaging and usage guide"
```

### Task 11: Final Verification Before Handoff

**Files:**
- Test: `bed-annotator/src-tauri/tests/*.rs`
- Test: `bed-annotator/src/**/*`

- [ ] **Step 1: Run Rust tests**

Run:

```powershell
cargo test
```

Expected: PASS for parser, annotation, nearest-gene, and export tests.

- [ ] **Step 2: Run frontend checks**

Run:

```powershell
npm run build
```

Expected: PASS and frontend assets compile cleanly.

- [ ] **Step 3: Run the packaged desktop build**

Run:

```powershell
npm run tauri build
```

Expected: PASS and `.exe` output exists.

- [ ] **Step 4: Perform one manual sample run**

```text
Inputs:
- example.bed
- example.gtf
- promoter window upstream=2000 downstream=500

Verify:
- each peak gets one final region_class
- nearest gene and distance_to_tss are populated
- summary percentages add up to 1.0
```

- [ ] **Step 5: Commit final polish**

```powershell
git add bed-annotator
git commit -m "chore: finalize bed annotator release candidate"
```

## Implementation Notes

- Prefer TSV over CSV for genomics outputs to avoid issues with commas in free-text attributes.
- Normalize chromosome names only if both inputs can be reconciled safely; otherwise surface a clear mismatch error.
- Treat BED coordinates as 0-based half-open and GTF/GFF3 feature coordinates as 1-based closed, with explicit conversion in the parser layer.
- Use a deterministic region precedence: `Promoter > Exon > Intron > Intergenic`.
- The nearest gene is always defined by absolute distance to TSS, even when the peak is intergenic.
- The first release should return one primary annotation per peak. Multi-gene annotation can be added later without breaking the table format by appending extra columns.

## Self-Review

- **Spec coverage:** The plan covers desktop packaging, local BED + GTF/GFF3 loading, nearest-gene annotation, promoter/exon/intron/intergenic classification, result export, and GUI-based execution.
- **Placeholder scan:** Remaining prose placeholders are limited to explanatory comments, not implementation gaps. Each task has concrete files, commands, and expected outcomes.
- **Type consistency:** The plan uses one stable vocabulary across tasks: `Peak`, `GeneRecord`, `RegionClass`, `GenomeIndex`, `AnnotationRequest`, and `AnnotationResponse`.
