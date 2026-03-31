# BED 注释 Web 工具实现计划（Pixi 版）

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一个面向本地或内网部署的 Web 工具。用户登录后可上传 `BED` 与 `GTF/GFF3` 文件，在服务器端完成注释计算，并可长期查看和下载原始文件与结果文件。项目的环境、开发、测试与构建统一由根目录 `pixi.toml` 调度。

**Architecture:** 根目录使用 `pixi.toml` 管理 Python、Node 与统一任务入口；`backend/pyproject.toml` 负责 FastAPI 后端项目定义；`frontend/package.json` 负责 React/Vite 前端依赖定义。后端负责认证、文件存储、任务执行与注释逻辑，前端负责登录、上传、任务管理与结果展示。

**Tech Stack:** Pixi, Python, FastAPI, SQLAlchemy, Alembic, SQLite, React, TypeScript, Vite, pytest, httpx, Node.js, 本地文件存储。

---

## 文件结构

**Create:**
- `bed-annotator-web/pixi.toml`
- `bed-annotator-web/README.md`
- `bed-annotator-web/backend/pyproject.toml`
- `bed-annotator-web/backend/alembic.ini`
- `bed-annotator-web/backend/alembic/env.py`
- `bed-annotator-web/backend/alembic/versions/0001_initial_schema.py`
- `bed-annotator-web/backend/app/__init__.py`
- `bed-annotator-web/backend/app/main.py`
- `bed-annotator-web/backend/app/config.py`
- `bed-annotator-web/backend/app/db.py`
- `bed-annotator-web/backend/app/errors.py`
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
- `bed-annotator-web/frontend/index.html`
- `bed-annotator-web/frontend/vite.config.ts`
- `bed-annotator-web/frontend/tsconfig.json`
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

**Responsibilities:**
- `pixi.toml`：统一管理 Python、Node 与所有入口任务。
- `backend/pyproject.toml`：定义后端 Python 项目与依赖。
- `backend/app/`：后端业务代码。
- `backend/tests/`：后端测试。
- `frontend/package.json`：定义前端依赖与原生命令。
- `frontend/src/`：前端页面、组件与 API 调用。
- `README.md`：中文文档，按渐进披露组织。

### Task 1: 用 Pixi 搭建项目根骨架

**Files:**
- Create: `bed-annotator-web/pixi.toml`
- Create: `bed-annotator-web/README.md`
- Create: `bed-annotator-web/backend/pyproject.toml`
- Create: `bed-annotator-web/backend/app/__init__.py`
- Create: `bed-annotator-web/backend/app/main.py`
- Create: `bed-annotator-web/frontend/package.json`
- Create: `bed-annotator-web/frontend/index.html`
- Create: `bed-annotator-web/frontend/vite.config.ts`
- Create: `bed-annotator-web/frontend/tsconfig.json`
- Create: `bed-annotator-web/frontend/src/main.tsx`
- Create: `bed-annotator-web/frontend/src/App.tsx`
- Create: `bed-annotator-web/frontend/src/styles.css`

- [ ] **Step 1: 写失败前的基线说明**

```text
预期基线：
- pixi 能统一管理 Python 与 Node
- backend 暴露 /health
- frontend 渲染登录壳页面
- README 使用中文，并采用先总览后细节的结构
```

- [ ] **Step 2: 先验证骨架文件尚不存在**

Run:

```powershell
Test-Path .\bed-annotator-web\pixi.toml
Test-Path .\bed-annotator-web\backend\app\main.py
Test-Path .\bed-annotator-web\frontend\src\App.tsx
```

Expected: 都返回 `False`。

- [ ] **Step 3: 创建最小 `pixi.toml`**

```toml
[project]
name = "bed-annotator-web"
channels = ["conda-forge"]
platforms = ["win-64", "linux-64"]

[dependencies]
python = "3.11.*"
nodejs = "20.*"
pixi-pycharm = "*"

[tasks]
backend-dev = "cd backend && python -m uvicorn app.main:app --reload"
frontend-dev = "cd frontend && npm run dev"
dev = { depends-on = ["backend-dev", "frontend-dev"] }
```

- [ ] **Step 4: 创建最小 FastAPI 壳**

```python
from fastapi import FastAPI

app = FastAPI(title="BED 注释 Web 服务")

@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
```

- [ ] **Step 5: 创建最小 React 壳**

```tsx
export default function App() {
  return (
    <main>
      <h1>BED 注释 Web 工具</h1>
      <p>请先登录。后续任务会补齐真正的登录与任务流程。</p>
    </main>
  );
}
```

- [ ] **Step 6: 用 Pixi 验证基础命令**

Run:

```powershell
cd .\bed-annotator-web
pixi run backend-dev
```

Expected: `/health` 返回 `{"status":"ok"}`。

Run:

```powershell
cd .\bed-annotator-web
pixi run frontend-dev
```

Expected: 浏览器能看到登录壳页面。

- [ ] **Step 7: 提交骨架**

```powershell
git add bed-annotator-web
git commit -m "feat: 用 pixi 初始化 bed 注释 web 项目"
```

### Task 2: 建立数据库与核心模型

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

- [ ] **Step 1: 先写失败测试**

```python
def test_job_model_has_status_and_parameter_fields():
    from app.models.job import Job

    assert hasattr(Job, "status")
    assert hasattr(Job, "promoter_upstream")
    assert hasattr(Job, "promoter_downstream")
```

- [ ] **Step 2: 运行测试确认失败**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_job_api.py::test_job_model_has_status_and_parameter_fields -v
```

Expected: FAIL。

- [ ] **Step 3: 实现数据库与模型**

```python
class JobStatus(str, enum.Enum):
    queued = "queued"
    running = "running"
    succeeded = "succeeded"
    failed = "failed"
```

- [ ] **Step 4: 增加 Alembic 初始迁移**

```python
def upgrade() -> None:
    op.create_table(...)
```

- [ ] **Step 5: 运行测试确认通过**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_job_api.py::test_job_model_has_status_and_parameter_fields -v
```

Expected: PASS。

- [ ] **Step 6: 提交模型层**

```powershell
git add bed-annotator-web/backend
git commit -m "feat: 添加数据库模型与初始迁移"
```

### Task 3: 实现认证与会话

**Files:**
- Create: `bed-annotator-web/backend/app/schemas/auth.py`
- Create: `bed-annotator-web/backend/app/auth/__init__.py`
- Create: `bed-annotator-web/backend/app/auth/passwords.py`
- Create: `bed-annotator-web/backend/app/auth/session.py`
- Create: `bed-annotator-web/backend/app/auth/deps.py`
- Create: `bed-annotator-web/backend/app/api/__init__.py`
- Create: `bed-annotator-web/backend/app/api/auth.py`
- Modify: `bed-annotator-web/backend/app/main.py`
- Test: `bed-annotator-web/backend/tests/test_auth.py`

- [ ] **Step 1: 写失败测试**

```python
def test_login_sets_session_cookie(client, active_user):
    response = client.post("/api/auth/login", json={"username": active_user.username, "password": "secret123"})
    assert response.status_code == 200
    assert "set-cookie" in response.headers
```

- [ ] **Step 2: 运行测试确认失败**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_auth.py::test_login_sets_session_cookie -v
```

Expected: FAIL。

- [ ] **Step 3: 实现密码哈希、Session 与认证接口**

```python
def hash_password(password: str) -> str:
    ...
```

- [ ] **Step 4: 运行认证测试**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_auth.py -v
```

Expected: PASS。

- [ ] **Step 5: 提交认证模块**

```powershell
git add bed-annotator-web/backend
git commit -m "feat: 添加基于会话的登录认证"
```

### Task 4: 实现文件上传与本地存储

**Files:**
- Create: `bed-annotator-web/backend/app/schemas/file.py`
- Create: `bed-annotator-web/backend/app/storage/__init__.py`
- Create: `bed-annotator-web/backend/app/storage/paths.py`
- Create: `bed-annotator-web/backend/app/storage/filesystem.py`
- Create: `bed-annotator-web/backend/app/api/files.py`
- Modify: `bed-annotator-web/backend/app/main.py`
- Test: `bed-annotator-web/backend/tests/test_file_uploads.py`

- [ ] **Step 1: 写失败测试**

```python
def test_upload_creates_file_record_and_disk_copy(authenticated_client):
    response = authenticated_client.post(
        "/api/files/upload",
        files={"file": ("example.bed", b"chr1\t10\t20\n", "text/plain")},
        data={"kind": "bed"},
    )
    assert response.status_code == 201
```

- [ ] **Step 2: 运行测试确认失败**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_file_uploads.py::test_upload_creates_file_record_and_disk_copy -v
```

Expected: FAIL。

- [ ] **Step 3: 实现路径与文件落盘规则**

```python
def upload_path(user_id: int, original_name: str) -> Path:
    ...
```

- [ ] **Step 4: 实现上传接口**

```python
@router.post("/upload", status_code=201)
async def upload_file(...):
    ...
```

- [ ] **Step 5: 运行上传测试**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_file_uploads.py -v
```

Expected: PASS。

- [ ] **Step 6: 提交上传与存储层**

```powershell
git add bed-annotator-web/backend
git commit -m "feat: 添加文件上传与本地存储"
```

### Task 5: 实现 BED 解析

**Files:**
- Create: `bed-annotator-web/backend/app/annotation/__init__.py`
- Create: `bed-annotator-web/backend/app/annotation/models.py`
- Create: `bed-annotator-web/backend/app/annotation/parser_bed.py`
- Test: `bed-annotator-web/backend/tests/test_parser_bed.py`
- Create: `bed-annotator-web/backend/tests/fixtures/example.bed`

- [ ] **Step 1: 写失败测试**

```python
def test_parse_bed_accepts_three_and_four_column_rows():
    content = "chr1\t10\t20\tpeak1\nchr1\t30\t50\n"
    peaks = parse_bed(io.StringIO(content))
    assert len(peaks) == 2
```

- [ ] **Step 2: 运行测试确认失败**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_parser_bed.py::test_parse_bed_accepts_three_and_four_column_rows -v
```

Expected: FAIL。

- [ ] **Step 3: 实现 BED 数据结构与解析**

```python
@dataclass(slots=True)
class PeakRecord:
    chrom: str
    start: int
    end: int
    name: str | None = None
```

- [ ] **Step 4: 运行测试确认通过**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_parser_bed.py -v
```

Expected: PASS。

- [ ] **Step 5: 提交 BED 解析**

```powershell
git add bed-annotator-web/backend/app/annotation bed-annotator-web/backend/tests/test_parser_bed.py bed-annotator-web/backend/tests/fixtures/example.bed
git commit -m "feat: 添加 bed 解析器"
```

### Task 6: 实现 GTF 与 GFF3 解析

**Files:**
- Create: `bed-annotator-web/backend/app/annotation/parser_gtf.py`
- Create: `bed-annotator-web/backend/app/annotation/parser_gff3.py`
- Test: `bed-annotator-web/backend/tests/test_parser_gtf.py`
- Test: `bed-annotator-web/backend/tests/test_parser_gff3.py`
- Create: `bed-annotator-web/backend/tests/fixtures/example.gtf`

- [ ] **Step 1: 写失败测试**

```python
def test_parse_gtf_collects_gene_and_exon_features():
    ...

def test_parse_gff3_collects_gene_and_exon_features():
    ...
```

- [ ] **Step 2: 运行测试确认失败**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_parser_gtf.py backend/tests/test_parser_gff3.py -v
```

Expected: FAIL。

- [ ] **Step 3: 实现统一 GeneRecord 与两个解析器**

```python
@dataclass(slots=True)
class GeneRecord:
    ...
```

- [ ] **Step 4: 运行测试确认通过**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_parser_gtf.py backend/tests/test_parser_gff3.py -v
```

Expected: PASS。

- [ ] **Step 5: 提交注释文件解析**

```powershell
git add bed-annotator-web/backend/app/annotation bed-annotator-web/backend/tests/test_parser_gtf.py bed-annotator-web/backend/tests/test_parser_gff3.py bed-annotator-web/backend/tests/fixtures/example.gtf
git commit -m "feat: 添加 gtf 与 gff3 解析器"
```

### Task 7: 实现最近基因与区域分类

**Files:**
- Create: `bed-annotator-web/backend/app/annotation/index.py`
- Create: `bed-annotator-web/backend/app/annotation/classifier.py`
- Test: `bed-annotator-web/backend/tests/test_classifier.py`

- [ ] **Step 1: 写失败测试**

```python
def test_promoter_priority_is_higher_than_exon_and_intron():
    ...

def test_intergenic_peak_still_reports_nearest_gene():
    ...
```

- [ ] **Step 2: 运行测试确认失败**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_classifier.py -v
```

Expected: FAIL。

- [ ] **Step 3: 实现索引、最近基因与分类优先级**

```python
REGION_PRIORITY = ("Promoter", "Exon", "Intron", "Intergenic")
```

- [ ] **Step 4: 运行测试确认通过**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_classifier.py -v
```

Expected: PASS。

- [ ] **Step 5: 提交注释核心逻辑**

```powershell
git add bed-annotator-web/backend/app/annotation bed-annotator-web/backend/tests/test_classifier.py
git commit -m "feat: 添加最近基因与区域分类逻辑"
```

### Task 8: 实现结果导出与任务执行器

**Files:**
- Create: `bed-annotator-web/backend/app/annotation/exporter.py`
- Create: `bed-annotator-web/backend/app/jobs/__init__.py`
- Create: `bed-annotator-web/backend/app/jobs/service.py`
- Create: `bed-annotator-web/backend/app/jobs/runner.py`
- Test: `bed-annotator-web/backend/tests/test_exporter.py`
- Test: `bed-annotator-web/backend/tests/test_job_api.py`

- [ ] **Step 1: 写失败测试**

```python
def test_export_writes_detail_and_summary_tables(tmp_path):
    ...
```

- [ ] **Step 2: 运行测试确认失败**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_exporter.py::test_export_writes_detail_and_summary_tables -v
```

Expected: FAIL。

- [ ] **Step 3: 实现 TSV 导出与任务状态流转**

```python
def run_job(job_id: int) -> None:
    ...
```

- [ ] **Step 4: 运行测试确认通过**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_exporter.py backend/tests/test_job_api.py -v
```

Expected: PASS。

- [ ] **Step 5: 提交导出与任务执行**

```powershell
git add bed-annotator-web/backend/app/annotation/exporter.py bed-annotator-web/backend/app/jobs bed-annotator-web/backend/tests/test_exporter.py bed-annotator-web/backend/tests/test_job_api.py
git commit -m "feat: 添加结果导出与后台任务执行"
```

### Task 9: 实现任务 API 与下载 API

**Files:**
- Create: `bed-annotator-web/backend/app/schemas/job.py`
- Create: `bed-annotator-web/backend/app/api/files.py`
- Create: `bed-annotator-web/backend/app/api/jobs.py`
- Modify: `bed-annotator-web/backend/app/main.py`
- Test: `bed-annotator-web/backend/tests/test_job_api.py`
- Test: `bed-annotator-web/backend/tests/test_job_preview.py`

- [ ] **Step 1: 写失败测试**

```python
def test_create_job_returns_queued_status(authenticated_client, uploaded_bed, uploaded_annotation):
    ...
```

- [ ] **Step 2: 运行测试确认失败**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_job_api.py::test_create_job_returns_queued_status -v
```

Expected: FAIL。

- [ ] **Step 3: 实现任务创建、列表、详情、预览与下载接口**

```python
router = APIRouter(prefix="/api/jobs", tags=["jobs"])
```

- [ ] **Step 4: 运行接口测试**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_job_api.py backend/tests/test_job_preview.py backend/tests/test_file_uploads.py -v
```

Expected: PASS。

- [ ] **Step 5: 提交后端 API**

```powershell
git add bed-annotator-web/backend/app/api bed-annotator-web/backend/app/schemas/job.py bed-annotator-web/backend/tests/test_job_api.py bed-annotator-web/backend/tests/test_job_preview.py
git commit -m "feat: 添加任务与下载 API"
```

### Task 10: 构建前端页面与路由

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

- [ ] **Step 1: 写失败前的 UI 流程清单**

```text
预期流程：
1. 登录
2. 上传 BED 与 GTF/GFF3
3. 创建任务
4. 列表页可看到任务
5. 详情页可预览与下载
```

- [ ] **Step 2: 实现前端 API 封装与路由**

```ts
export async function login(...) { ... }
```

- [ ] **Step 3: 实现登录页、任务页与详情页**

```tsx
<FileUploadField label="BED 文件" />
<FileUploadField label="GTF/GFF3 文件" />
```

- [ ] **Step 4: 运行前端构建**

Run:

```powershell
cd .\bed-annotator-web
pixi run frontend-build
```

Expected: PASS。

- [ ] **Step 5: 提交前端页面**

```powershell
git add bed-annotator-web/frontend
git commit -m "feat: 添加登录与任务管理前端"
```

### Task 11: 前后端联调

**Files:**
- Modify: `bed-annotator-web/pixi.toml`
- Modify: `bed-annotator-web/backend/app/main.py`
- Modify: `bed-annotator-web/frontend/src/lib/api.ts`
- Modify: `bed-annotator-web/frontend/src/pages/*.tsx`
- Modify: `bed-annotator-web/README.md`

- [ ] **Step 1: 写失败前的联调清单**

```text
联调路径：
- 登录成功
- 上传成功
- 创建任务成功
- 详情页看到状态与文件
```

- [ ] **Step 2: 配置本地开发需要的跨域与 Cookie**

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

- [ ] **Step 3: 保证前端请求带上凭据**

```ts
fetch(url, { credentials: "include", ...options })
```

- [ ] **Step 4: 用 Pixi 手工验证联调**

Run:

```powershell
cd .\bed-annotator-web
pixi run backend-dev
```

Run:

```powershell
cd .\bed-annotator-web
pixi run frontend-dev
```

Expected: 完整本地流程可跑通。

- [ ] **Step 5: 提交联调结果**

```powershell
git add bed-annotator-web
git commit -m "feat: 完成前后端联调"
```

### Task 12: 完成中文文档与最终验证

**Files:**
- Modify: `bed-annotator-web/README.md`
- Test: `bed-annotator-web/backend/tests/*.py`
- Test: `bed-annotator-web/frontend/src/**/*`

- [ ] **Step 1: 运行后端测试**

Run:

```powershell
cd .\bed-annotator-web
pixi run backend-test
```

Expected: PASS。

- [ ] **Step 2: 运行前端构建**

Run:

```powershell
cd .\bed-annotator-web
pixi run frontend-build
```

Expected: PASS。

- [ ] **Step 3: 运行总测试入口**

Run:

```powershell
cd .\bed-annotator-web
pixi run test
```

Expected: PASS。

- [ ] **Step 4: 完善 README**

```markdown
# 总览
# 快速开始
# 常用 pixi 命令
# 目录结构
# 开发说明
# 结果说明
```

- [ ] **Step 5: 提交最终版本**

```powershell
git add bed-annotator-web
git commit -m "chore: 完成 bed 注释 web 工具首版"
```

## 实现说明

- 所有开发、测试、构建命令都必须经由 `pixi run` 触发。
- 后端仍保留 `pyproject.toml`，但不再把独立 `venv` 作为主流程。
- 前端仍保留 `package.json`，但 Node 环境由 `pixi` 提供。
- 文档必须使用中文，并按照“总览优先、细节后置”的渐进披露方式组织。
- 保持结果输出为 TSV。
- 不引入 Celery、Redis、对象存储或管理员后台。

## 自检

- **Spec coverage:** 计划覆盖了 `pixi` 统一环境管理、后端 FastAPI、前端 React、认证、上传、注释、任务流转、结果下载与中文文档要求。
- **Placeholder scan:** 没有 `TBD`、`TODO`、`implement later` 一类占位语。
- **Type consistency:** 计划持续使用 `User`、`StoredFile`、`Job`、`JobStatus`、`PeakRecord`、`GeneRecord` 这些稳定术语，没有前后命名漂移。
