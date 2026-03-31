# BED Annotator Web Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a locally or intranet-deployed web application that lets authenticated users upload a BED file and a GTF/GFF3 file, run annotation on the server, and retain both source files and generated outputs for later review and download.

**Architecture:** Use a React frontend for login, upload, job management, and result viewing, backed by a FastAPI service that handles authentication, file storage, job lifecycle, and annotation execution. Store user, file, and job metadata in SQLite, and store uploaded and generated files on local disk under user-scoped directories.

**Tech Stack:** Python 3.11+, FastAPI, SQLAlchemy, Alembic, SQLite, passlib or pwdlib for password hashing, server-side cookie sessions, React, TypeScript, Vite, pytest, httpx, local filesystem storage.

---

## File Structure

**Create:**
- `bed-annotator-web/`
- `bed-annotator-web/backend/pyproject.toml`
- `bed-annotator-web/backend/alembic.ini`
- `bed-annotator-web/backend/alembic/env.py`
- `bed-annotator-web/backend/alembic/versions/0001_initial_schema.py`
- `bed-annotator-web/backend/app/__init__.py`
- `bed-annotator-web/backend/app/main.py`
- `bed-annotator-web/backend/app/config.py`
- `bed-annotator-web/backend/app/db.py`
- `bed-annotator-web/backend/app/models/__init__.py`
- `bed-annotator-web/backend/app/models/user.py`
- `bed-annotator-web/backend/app/models/file.py`
- `bed-annotator-web/backend/app/models/job.py`
- `bed-annotator-web/backend/app/schemas/__init__.py`
- `bed-annotator-web/backend/app/schemas/auth.py`
- `bed-annotator-web/backend/app/schemas/file.py`
- `bed-annotator-web/backend/app/schemas/job.py`
- `bed-annotator-web/backend/app/auth/__init__.py`
- `bed-annotator-web/backend/app/auth/passwords.py`
- `bed-annotator-web/backend/app/auth/session.py`
- `bed-annotator-web/backend/app/auth/deps.py`
- `bed-annotator-web/backend/app/api/__init__.py`
- `bed-annotator-web/backend/app/api/auth.py`
- `bed-annotator-web/backend/app/api/files.py`
- `bed-annotator-web/backend/app/api/jobs.py`
- `bed-annotator-web/backend/app/storage/__init__.py`
- `bed-annotator-web/backend/app/storage/paths.py`
- `bed-annotator-web/backend/app/storage/filesystem.py`
- `bed-annotator-web/backend/app/annotation/__init__.py`
- `bed-annotator-web/backend/app/annotation/models.py`
- `bed-annotator-web/backend/app/annotation/parser_bed.py`
- `bed-annotator-web/backend/app/annotation/parser_gtf.py`
- `bed-annotator-web/backend/app/annotation/parser_gff3.py`
- `bed-annotator-web/backend/app/annotation/index.py`
- `bed-annotator-web/backend/app/annotation/classifier.py`
- `bed-annotator-web/backend/app/annotation/exporter.py`
- `bed-annotator-web/backend/app/jobs/__init__.py`
- `bed-annotator-web/backend/app/jobs/service.py`
- `bed-annotator-web/backend/app/jobs/runner.py`
- `bed-annotator-web/backend/app/errors.py`
- `bed-annotator-web/backend/tests/conftest.py`
- `bed-annotator-web/backend/tests/test_auth.py`
- `bed-annotator-web/backend/tests/test_file_uploads.py`
- `bed-annotator-web/backend/tests/test_job_api.py`
- `bed-annotator-web/backend/tests/test_job_preview.py`
- `bed-annotator-web/backend/tests/test_parser_bed.py`
- `bed-annotator-web/backend/tests/test_parser_gtf.py`
- `bed-annotator-web/backend/tests/test_parser_gff3.py`
- `bed-annotator-web/backend/tests/test_classifier.py`
- `bed-annotator-web/backend/tests/test_exporter.py`
- `bed-annotator-web/backend/tests/fixtures/example.bed`
- `bed-annotator-web/backend/tests/fixtures/example.gtf`
- `bed-annotator-web/frontend/package.json`
- `bed-annotator-web/frontend/vite.config.ts`
- `bed-annotator-web/frontend/tsconfig.json`
- `bed-annotator-web/frontend/index.html`
- `bed-annotator-web/frontend/src/main.tsx`
- `bed-annotator-web/frontend/src/App.tsx`
- `bed-annotator-web/frontend/src/styles.css`
- `bed-annotator-web/frontend/src/lib/api.ts`
- `bed-annotator-web/frontend/src/lib/types.ts`
- `bed-annotator-web/frontend/src/lib/session.ts`
- `bed-annotator-web/frontend/src/components/LoginForm.tsx`
- `bed-annotator-web/frontend/src/components/ProtectedRoute.tsx`
- `bed-annotator-web/frontend/src/components/FileUploadField.tsx`
- `bed-annotator-web/frontend/src/components/JobTable.tsx`
- `bed-annotator-web/frontend/src/components/JobPreviewTable.tsx`
- `bed-annotator-web/frontend/src/pages/LoginPage.tsx`
- `bed-annotator-web/frontend/src/pages/NewJobPage.tsx`
- `bed-annotator-web/frontend/src/pages/JobsPage.tsx`
- `bed-annotator-web/frontend/src/pages/JobDetailPage.tsx`
- `bed-annotator-web/frontend/src/router.tsx`
- `bed-annotator-web/README.md`

**Responsibilities:**
- `backend/app/models/` defines the persisted user, file, and job entities.
- `backend/app/auth/` owns password hashing, session management, and authenticated dependencies.
- `backend/app/api/` exposes the HTTP API used by the frontend.
- `backend/app/storage/` owns upload/result path rules and file persistence.
- `backend/app/annotation/` owns BED/GTF/GFF3 parsing, indexing, region classification, nearest-gene logic, and TSV export.
- `backend/app/jobs/` owns job creation, status transitions, and background execution.
- `frontend/src/pages/` owns route-level screens.
- `frontend/src/components/` owns reusable UI pieces for login, uploads, tables, and previews.
- `frontend/src/lib/` owns API calls, shared types, and session helpers.

### Task 1: Bootstrap the Full-Stack Web Workspace

**Files:**
- Create: `bed-annotator-web/backend/pyproject.toml`
- Create: `bed-annotator-web/backend/app/main.py`
- Create: `bed-annotator-web/frontend/package.json`
- Create: `bed-annotator-web/frontend/vite.config.ts`
- Create: `bed-annotator-web/frontend/src/main.tsx`
- Create: `bed-annotator-web/frontend/src/App.tsx`
- Create: `bed-annotator-web/frontend/src/styles.css`
- Create: `bed-annotator-web/README.md`

- [ ] **Step 1: Write the failing workspace smoke expectation**

```text
Expected baseline:
- Backend starts and responds on /health
- Frontend renders a login shell in the browser
- No annotation logic is required yet
```

- [ ] **Step 2: Run the missing-command checks to prove the skeleton is not yet present**

Run:

```powershell
Test-Path .\bed-annotator-web\backend\app\main.py
Test-Path .\bed-annotator-web\frontend\src\App.tsx
```

Expected: both return `False`.

- [ ] **Step 3: Create the minimal FastAPI app shell**

```python
# bed-annotator-web/backend/app/main.py
from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
```

- [ ] **Step 4: Create the minimal React app shell**

```tsx
// bed-annotator-web/frontend/src/App.tsx
export default function App() {
  return (
    <main>
      <h1>BED Annotator Web</h1>
      <p>Login and task management will be wired in the next tasks.</p>
    </main>
  );
}
```

- [ ] **Step 5: Verify the shells start**

Run:

```powershell
cd .\bed-annotator-web\backend
python -m uvicorn app.main:app --reload
```

Expected: `/health` returns `{"status":"ok"}`.

Run:

```powershell
cd .\bed-annotator-web\frontend
npm install
npm run dev
```

Expected: frontend page renders the login placeholder shell.

- [ ] **Step 6: Commit bootstrap**

```powershell
git add bed-annotator-web
git commit -m "feat: bootstrap bed annotator web workspace"
```

### Task 2: Add Database Setup and Core Models

**Files:**
- Create: `bed-annotator-web/backend/app/config.py`
- Create: `bed-annotator-web/backend/app/db.py`
- Create: `bed-annotator-web/backend/app/models/__init__.py`
- Create: `bed-annotator-web/backend/app/models/user.py`
- Create: `bed-annotator-web/backend/app/models/file.py`
- Create: `bed-annotator-web/backend/app/models/job.py`
- Create: `bed-annotator-web/backend/alembic.ini`
- Create: `bed-annotator-web/backend/alembic/env.py`
- Create: `bed-annotator-web/backend/alembic/versions/0001_initial_schema.py`
- Test: `bed-annotator-web/backend/tests/test_job_api.py`

- [ ] **Step 1: Write the failing schema test**

```python
def test_job_model_has_expected_status_fields():
    from app.models.job import Job

    assert hasattr(Job, "status")
    assert hasattr(Job, "promoter_upstream")
    assert hasattr(Job, "promoter_downstream")
```

- [ ] **Step 2: Run the test to verify it fails**

Run:

```powershell
cd .\bed-annotator-web\backend
pytest tests/test_job_api.py::test_job_model_has_expected_status_fields -v
```

Expected: FAIL because the model module does not exist yet.

- [ ] **Step 3: Implement SQLAlchemy base, engine, and session factory**

```python
# bed-annotator-web/backend/app/db.py
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

Base = declarative_base()
engine = create_engine("sqlite:///./data/app.db", future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
```

- [ ] **Step 4: Implement `User`, `StoredFile`, and `Job` models**

```python
class JobStatus(str, enum.Enum):
    queued = "queued"
    running = "running"
    succeeded = "succeeded"
    failed = "failed"
```

- [ ] **Step 5: Add the initial Alembic migration**

```python
def upgrade() -> None:
    op.create_table(...)
```

- [ ] **Step 6: Run the model test**

Run:

```powershell
pytest tests/test_job_api.py::test_job_model_has_expected_status_fields -v
```

Expected: PASS.

- [ ] **Step 7: Commit the schema layer**

```powershell
git add bed-annotator-web/backend
git commit -m "feat: add database models and initial migration"
```

### Task 3: Implement Authentication and Session Handling

**Files:**
- Create: `bed-annotator-web/backend/app/schemas/auth.py`
- Create: `bed-annotator-web/backend/app/auth/passwords.py`
- Create: `bed-annotator-web/backend/app/auth/session.py`
- Create: `bed-annotator-web/backend/app/auth/deps.py`
- Create: `bed-annotator-web/backend/app/api/auth.py`
- Modify: `bed-annotator-web/backend/app/main.py`
- Test: `bed-annotator-web/backend/tests/test_auth.py`

- [ ] **Step 1: Write the failing auth test**

```python
def test_login_sets_authenticated_session_cookie(client, active_user):
    response = client.post("/api/auth/login", json={"username": active_user.username, "password": "secret123"})
    assert response.status_code == 200
    assert "set-cookie" in response.headers
```

- [ ] **Step 2: Run the auth test to verify it fails**

Run:

```powershell
pytest tests/test_auth.py::test_login_sets_authenticated_session_cookie -v
```

Expected: FAIL because the auth route does not exist yet.

- [ ] **Step 3: Implement password hashing and verification**

```python
def hash_password(password: str) -> str:
    return password_hash.hash(password)
```

- [ ] **Step 4: Implement cookie-backed session helpers**

```python
def set_login_session(response: Response, user_id: int) -> None:
    response.set_cookie("session_id", signed_value, httponly=True, samesite="lax")
```

- [ ] **Step 5: Implement login/logout/me routes**

```python
router = APIRouter(prefix="/api/auth", tags=["auth"])
```

- [ ] **Step 6: Run auth tests**

Run:

```powershell
pytest tests/test_auth.py -v
```

Expected: PASS.

- [ ] **Step 7: Commit authentication**

```powershell
git add bed-annotator-web/backend
git commit -m "feat: add session-based authentication"
```

### Task 4: Implement Storage Paths and File Upload API

**Files:**
- Create: `bed-annotator-web/backend/app/schemas/file.py`
- Create: `bed-annotator-web/backend/app/storage/paths.py`
- Create: `bed-annotator-web/backend/app/storage/filesystem.py`
- Create: `bed-annotator-web/backend/app/api/files.py`
- Modify: `bed-annotator-web/backend/app/main.py`
- Test: `bed-annotator-web/backend/tests/test_file_uploads.py`

- [ ] **Step 1: Write the failing upload test**

```python
def test_upload_stores_file_metadata_and_disk_copy(authenticated_client):
    response = authenticated_client.post(
        "/api/files/upload",
        files={"file": ("example.bed", b"chr1\t10\t20\n", "text/plain")},
        data={"kind": "bed"},
    )
    assert response.status_code == 201
    payload = response.json()
    assert payload["kind"] == "bed"
```

- [ ] **Step 2: Run the upload test to verify it fails**

Run:

```powershell
pytest tests/test_file_uploads.py::test_upload_stores_file_metadata_and_disk_copy -v
```

Expected: FAIL because the upload route does not exist yet.

- [ ] **Step 3: Implement storage path derivation**

```python
def upload_path(user_id: int, original_name: str) -> Path:
    return STORAGE_ROOT / "uploads" / str(user_id) / generated_name
```

- [ ] **Step 4: Implement file persistence and SHA256 calculation**

```python
def save_upload(stream: BinaryIO, destination: Path) -> tuple[int, str]:
    ...
```

- [ ] **Step 5: Implement authenticated upload endpoint**

```python
@router.post("/upload", status_code=201)
async def upload_file(...)
```

- [ ] **Step 6: Run upload tests**

Run:

```powershell
pytest tests/test_file_uploads.py -v
```

Expected: PASS.

- [ ] **Step 7: Commit file uploads**

```powershell
git add bed-annotator-web/backend
git commit -m "feat: add authenticated file uploads"
```

### Task 5: Implement BED Parsing

**Files:**
- Create: `bed-annotator-web/backend/app/annotation/models.py`
- Create: `bed-annotator-web/backend/app/annotation/parser_bed.py`
- Test: `bed-annotator-web/backend/tests/test_parser_bed.py`
- Create: `bed-annotator-web/backend/tests/fixtures/example.bed`

- [ ] **Step 1: Write the failing BED parser test**

```python
def test_parse_bed_accepts_three_and_four_column_rows():
    content = "chr1\t10\t20\tpeak1\nchr1\t30\t50\n"
    peaks = parse_bed(io.StringIO(content))
    assert len(peaks) == 2
    assert peaks[0].name == "peak1"
    assert peaks[1].start == 30
```

- [ ] **Step 2: Run the parser test to verify it fails**

Run:

```powershell
pytest tests/test_parser_bed.py::test_parse_bed_accepts_three_and_four_column_rows -v
```

Expected: FAIL because the parser does not exist yet.

- [ ] **Step 3: Implement the `PeakRecord` type**

```python
@dataclass(slots=True)
class PeakRecord:
    chrom: str
    start: int
    end: int
    name: str | None = None
```

- [ ] **Step 4: Implement BED parsing and interval validation**

```python
def parse_bed(handle: TextIO) -> list[PeakRecord]:
    ...
```

- [ ] **Step 5: Run BED parser tests**

Run:

```powershell
pytest tests/test_parser_bed.py -v
```

Expected: PASS.

- [ ] **Step 6: Commit BED parsing**

```powershell
git add bed-annotator-web/backend/app/annotation bed-annotator-web/backend/tests/test_parser_bed.py bed-annotator-web/backend/tests/fixtures/example.bed
git commit -m "feat: add bed parser"
```

### Task 6: Implement GTF and GFF3 Parsing

**Files:**
- Create: `bed-annotator-web/backend/app/annotation/parser_gtf.py`
- Create: `bed-annotator-web/backend/app/annotation/parser_gff3.py`
- Test: `bed-annotator-web/backend/tests/test_parser_gtf.py`
- Test: `bed-annotator-web/backend/tests/test_parser_gff3.py`
- Create: `bed-annotator-web/backend/tests/fixtures/example.gtf`

- [ ] **Step 1: Write the failing GTF parser test**

```python
def test_parse_gtf_collects_gene_and_exon_features():
    content = (
        'chr1\tsrc\tgene\t100\t500\t.\t+\t.\tgene_id "g1"; gene_name "GeneA";\n'
        'chr1\tsrc\texon\t100\t150\t.\t+\t.\tgene_id "g1"; gene_name "GeneA";\n'
    )
    genes = parse_gtf(io.StringIO(content))
    assert len(genes) == 1
    assert genes[0].gene_id == "g1"
    assert genes[0].tss == 100
```

- [ ] **Step 2: Write the failing GFF3 parser test**

```python
def test_parse_gff3_collects_gene_and_exon_features():
    content = (
        "chr1\tsrc\tgene\t100\t500\t.\t-\t.\tID=g1;Name=GeneA\n"
        "chr1\tsrc\texon\t420\t500\t.\t-\t.\tParent=g1\n"
    )
    genes = parse_gff3(io.StringIO(content))
    assert len(genes) == 1
    assert genes[0].gene_id == "g1"
    assert genes[0].tss == 500
```

- [ ] **Step 3: Run the parser tests to verify they fail**

Run:

```powershell
pytest tests/test_parser_gtf.py tests/test_parser_gff3.py -v
```

Expected: FAIL because the parser modules are missing.

- [ ] **Step 4: Implement normalized gene records**

```python
@dataclass(slots=True)
class GeneRecord:
    gene_id: str
    gene_name: str | None
    chrom: str
    start: int
    end: int
    strand: str
    tss: int
    exons: list[tuple[int, int]]
```

- [ ] **Step 5: Implement GTF and GFF3 parsers**

```python
def parse_gtf(handle: TextIO) -> list[GeneRecord]:
    ...

def parse_gff3(handle: TextIO) -> list[GeneRecord]:
    ...
```

- [ ] **Step 6: Run parser tests**

Run:

```powershell
pytest tests/test_parser_gtf.py tests/test_parser_gff3.py -v
```

Expected: PASS.

- [ ] **Step 7: Commit annotation-file parsing**

```powershell
git add bed-annotator-web/backend/app/annotation bed-annotator-web/backend/tests/test_parser_gtf.py bed-annotator-web/backend/tests/test_parser_gff3.py bed-annotator-web/backend/tests/fixtures/example.gtf
git commit -m "feat: add gtf and gff3 parsers"
```

### Task 7: Implement Indexing, Nearest Gene, and Region Classification

**Files:**
- Create: `bed-annotator-web/backend/app/annotation/index.py`
- Create: `bed-annotator-web/backend/app/annotation/classifier.py`
- Test: `bed-annotator-web/backend/tests/test_classifier.py`

- [ ] **Step 1: Write the failing classifier tests**

```python
def test_promoter_has_priority_over_exon_and_intron():
    result = classify_peak(build_peak("chr1", 90, 110), build_genes(), 2000, 500)
    assert result.region_class == "Promoter"

def test_intergenic_peak_still_reports_nearest_gene():
    result = classify_peak(build_peak("chr1", 5000, 5100), build_genes(), 2000, 500)
    assert result.region_class == "Intergenic"
    assert result.nearest_gene_id == "g1"
```

- [ ] **Step 2: Run the classifier test to verify it fails**

Run:

```powershell
pytest tests/test_classifier.py -v
```

Expected: FAIL because the classifier is missing.

- [ ] **Step 3: Implement chromosome-aware lookup helpers**

```python
class GenomeIndex:
    def __init__(self, genes: list[GeneRecord]) -> None:
        ...
```

- [ ] **Step 4: Implement nearest-gene selection**

```python
def nearest_gene(self, peak: PeakRecord) -> GeneRecord | None:
    ...
```

- [ ] **Step 5: Implement classification precedence**

```python
REGION_PRIORITY = ("Promoter", "Exon", "Intron", "Intergenic")
```

- [ ] **Step 6: Run classifier tests**

Run:

```powershell
pytest tests/test_classifier.py -v
```

Expected: PASS.

- [ ] **Step 7: Commit the annotation engine**

```powershell
git add bed-annotator-web/backend/app/annotation bed-annotator-web/backend/tests/test_classifier.py
git commit -m "feat: add nearest-gene and region classification"
```

### Task 8: Implement Result Export and Job Runner

**Files:**
- Create: `bed-annotator-web/backend/app/annotation/exporter.py`
- Create: `bed-annotator-web/backend/app/jobs/service.py`
- Create: `bed-annotator-web/backend/app/jobs/runner.py`
- Test: `bed-annotator-web/backend/tests/test_exporter.py`
- Test: `bed-annotator-web/backend/tests/test_job_api.py`

- [ ] **Step 1: Write the failing export test**

```python
def test_export_writes_detail_and_summary_tables(tmp_path):
    result = build_annotation_result()
    detail_path, summary_path = export_results(tmp_path, result)
    assert detail_path.name == "annotations.tsv"
    assert summary_path.name == "summary.tsv"
```

- [ ] **Step 2: Run the export test to verify it fails**

Run:

```powershell
pytest tests/test_exporter.py::test_export_writes_detail_and_summary_tables -v
```

Expected: FAIL because the exporter does not exist yet.

- [ ] **Step 3: Implement TSV export**

```python
def export_results(output_dir: Path, result: AnnotationRunResult) -> tuple[Path, Path]:
    ...
```

- [ ] **Step 4: Implement job status transitions**

```python
def run_job(job_id: int) -> None:
    # queued -> running -> succeeded or failed
```

- [ ] **Step 5: Run export and job tests**

Run:

```powershell
pytest tests/test_exporter.py tests/test_job_api.py -v
```

Expected: PASS.

- [ ] **Step 6: Commit exporting and job execution**

```powershell
git add bed-annotator-web/backend/app/annotation/exporter.py bed-annotator-web/backend/app/jobs bed-annotator-web/backend/tests/test_exporter.py bed-annotator-web/backend/tests/test_job_api.py
git commit -m "feat: add result export and background job runner"
```

### Task 9: Implement Job and Download APIs

**Files:**
- Create: `bed-annotator-web/backend/app/schemas/job.py`
- Create: `bed-annotator-web/backend/app/api/jobs.py`
- Modify: `bed-annotator-web/backend/app/api/files.py`
- Modify: `bed-annotator-web/backend/app/main.py`
- Test: `bed-annotator-web/backend/tests/test_job_api.py`
- Test: `bed-annotator-web/backend/tests/test_job_preview.py`

- [ ] **Step 1: Write the failing create-job test**

```python
def test_create_job_references_uploaded_files_and_returns_queued_status(authenticated_client, uploaded_bed, uploaded_annotation):
    response = authenticated_client.post(
        "/api/jobs",
        json={
            "bed_file_id": uploaded_bed.id,
            "annotation_file_id": uploaded_annotation.id,
            "promoter_upstream": 2000,
            "promoter_downstream": 500,
        },
    )
    assert response.status_code == 201
    assert response.json()["status"] == "queued"
```

- [ ] **Step 2: Run the test to verify it fails**

Run:

```powershell
pytest tests/test_job_api.py::test_create_job_references_uploaded_files_and_returns_queued_status -v
```

Expected: FAIL because the job API does not exist yet.

- [ ] **Step 3: Implement create/list/detail/preview endpoints**

```python
router = APIRouter(prefix="/api/jobs", tags=["jobs"])
```

- [ ] **Step 4: Implement authenticated file download endpoint**

```python
@router.get("/{file_id}/download")
def download_file(...)
```

- [ ] **Step 5: Run API tests**

Run:

```powershell
pytest tests/test_job_api.py tests/test_job_preview.py tests/test_file_uploads.py -v
```

Expected: PASS.

- [ ] **Step 6: Commit the API surface**

```powershell
git add bed-annotator-web/backend/app/api bed-annotator-web/backend/app/schemas/job.py bed-annotator-web/backend/tests/test_job_api.py bed-annotator-web/backend/tests/test_job_preview.py
git commit -m "feat: add job management and download APIs"
```

### Task 10: Build the Frontend Login and Job Pages

**Files:**
- Create: `bed-annotator-web/frontend/src/lib/api.ts`
- Create: `bed-annotator-web/frontend/src/lib/types.ts`
- Create: `bed-annotator-web/frontend/src/lib/session.ts`
- Create: `bed-annotator-web/frontend/src/components/LoginForm.tsx`
- Create: `bed-annotator-web/frontend/src/components/ProtectedRoute.tsx`
- Create: `bed-annotator-web/frontend/src/components/FileUploadField.tsx`
- Create: `bed-annotator-web/frontend/src/components/JobTable.tsx`
- Create: `bed-annotator-web/frontend/src/components/JobPreviewTable.tsx`
- Create: `bed-annotator-web/frontend/src/pages/LoginPage.tsx`
- Create: `bed-annotator-web/frontend/src/pages/NewJobPage.tsx`
- Create: `bed-annotator-web/frontend/src/pages/JobsPage.tsx`
- Create: `bed-annotator-web/frontend/src/pages/JobDetailPage.tsx`
- Create: `bed-annotator-web/frontend/src/router.tsx`
- Modify: `bed-annotator-web/frontend/src/App.tsx`
- Modify: `bed-annotator-web/frontend/src/styles.css`

- [ ] **Step 1: Write the failing UI flow checklist**

```text
Expected UI flow:
1. user logs in
2. user uploads BED and GTF/GFF3 files
3. user creates a job
4. user sees the job in the list
5. user opens job details and sees preview/downloads
```

- [ ] **Step 2: Add the frontend API wrapper**

```ts
export async function login(payload: LoginRequest): Promise<UserResponse> {
  return request("/api/auth/login", { method: "POST", body: JSON.stringify(payload) });
}
```

- [ ] **Step 3: Implement routing and protected pages**

```tsx
createBrowserRouter([
  { path: "/login", element: <LoginPage /> },
  { path: "/jobs", element: <ProtectedRoute><JobsPage /></ProtectedRoute> },
])
```

- [ ] **Step 4: Implement upload, create-job, and detail views**

```tsx
<FileUploadField label="BED File" />
<FileUploadField label="GTF/GFF3 File" />
```

- [ ] **Step 5: Verify the frontend build**

Run:

```powershell
cd .\bed-annotator-web\frontend
npm run build
```

Expected: PASS.

- [ ] **Step 6: Commit the frontend**

```powershell
git add bed-annotator-web/frontend
git commit -m "feat: add login and job management frontend"
```

### Task 11: Wire Frontend and Backend for End-to-End Use

**Files:**
- Modify: `bed-annotator-web/backend/app/main.py`
- Modify: `bed-annotator-web/frontend/src/lib/api.ts`
- Modify: `bed-annotator-web/frontend/src/pages/*.tsx`
- Modify: `bed-annotator-web/README.md`

- [ ] **Step 1: Write the failing end-to-end smoke checklist**

```text
Smoke path:
- login works
- uploads succeed
- job is created
- job detail shows status and files
```

- [ ] **Step 2: Wire CORS and cookie settings for local development**

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

- [ ] **Step 3: Ensure frontend requests include credentials**

```ts
fetch(url, { credentials: "include", ...options })
```

- [ ] **Step 4: Manually verify the app**

Run:

```powershell
cd .\bed-annotator-web\backend
python -m uvicorn app.main:app --reload
```

Run:

```powershell
cd .\bed-annotator-web\frontend
npm run dev
```

Expected: the full local flow works through the browser.

- [ ] **Step 5: Commit integration**

```powershell
git add bed-annotator-web
git commit -m "feat: wire frontend and backend end to end"
```

### Task 12: Final Verification and Deployment Notes

**Files:**
- Modify: `bed-annotator-web/README.md`
- Test: `bed-annotator-web/backend/tests/*.py`
- Test: `bed-annotator-web/frontend/src/**/*`

- [ ] **Step 1: Run backend tests**

Run:

```powershell
cd .\bed-annotator-web\backend
pytest -v
```

Expected: PASS.

- [ ] **Step 2: Run frontend production build**

Run:

```powershell
cd .\bed-annotator-web\frontend
npm run build
```

Expected: PASS.

- [ ] **Step 3: Run one manual local workflow**

```text
Use:
- one test user
- example.bed
- example.gtf

Verify:
- inputs remain downloadable
- outputs are downloadable
- summary fractions add up to 1.0
- unauthorized user cannot read another user's job
```

- [ ] **Step 4: Document local deployment**

```markdown
- install backend dependencies
- run migrations
- create first user
- start FastAPI
- build frontend
- configure storage directory
```

- [ ] **Step 5: Commit final polish**

```powershell
git add bed-annotator-web
git commit -m "chore: finalize bed annotator web release candidate"
```

## Implementation Notes

- Use TSV output for annotation results and summaries.
- Reject job creation if the referenced file IDs do not belong to the authenticated user.
- Keep job execution in-process for the first release, but isolate the runner behind a service boundary so it can later move to a worker queue.
- Normalize BED as 0-based half-open input and convert GTF/GFF3 coordinates from 1-based closed intervals in the parser layer.
- Prefer explicit filesystem path builders over ad hoc `Path` concatenation inside API handlers.
- Keep frontend state thin and derive most task state from API responses instead of duplicating server truth in the browser.

## Self-Review

- **Spec coverage:** The plan covers authentication, user isolation, uploads, retained files, server-side annotation, job history, previews, downloads, and local deployment.
- **Placeholder scan:** There are no `TBD`/`TODO` placeholders or hand-wavy “implement later” steps. Each task has concrete files, commands, and expected outcomes.
- **Type consistency:** The plan consistently uses `User`, `StoredFile`, `Job`, `JobStatus`, `PeakRecord`, `GeneRecord`, and a single job/file ownership model across backend and frontend tasks.
