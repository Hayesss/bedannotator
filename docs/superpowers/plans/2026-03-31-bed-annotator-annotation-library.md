# BED Annotator Web 注释库与上传进度 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 为现有 Web 工具增加服务器预置注释库、命令行导入入口、前端注释版本选择和 BED 上传进度条，避免重复上传超大 GTF/GFF3 文件。

**Architecture:** 后端新增 `annotation_references` 数据模型、导入命令和查询 API；任务创建流程改为引用 `annotation_reference_id`，任务执行器从注释库路径读取注释文件。前端新建任务页不再上传 GTF/GFF3，而是加载可用注释版本并在上传 BED 时显示进度。

**Tech Stack:** Pixi, Python 3.11, FastAPI, SQLAlchemy, SQLite, React, TypeScript, Vite, pytest

---

## 文件结构

**Create:**
- `bed-annotator-web/backend/alembic/versions/0002_annotation_references.py`
- `bed-annotator-web/backend/app/models/annotation_reference.py`
- `bed-annotator-web/backend/app/schemas/annotation_reference.py`
- `bed-annotator-web/backend/app/api/annotation_references.py`
- `bed-annotator-web/backend/app/bootstrap/import_annotation.py`
- `bed-annotator-web/backend/tests/test_annotation_references.py`

**Modify:**
- `bed-annotator-web/backend/app/models/__init__.py`
- `bed-annotator-web/backend/app/models/job.py`
- `bed-annotator-web/backend/app/schemas/job.py`
- `bed-annotator-web/backend/app/api/jobs.py`
- `bed-annotator-web/backend/app/jobs/runner.py`
- `bed-annotator-web/backend/app/config.py`
- `bed-annotator-web/backend/app/main.py`
- `bed-annotator-web/backend/tests/conftest.py`
- `bed-annotator-web/backend/tests/test_job_api.py`
- `bed-annotator-web/backend/tests/test_exporter.py`
- `bed-annotator-web/frontend/src/lib/types.ts`
- `bed-annotator-web/frontend/src/lib/api.ts`
- `bed-annotator-web/frontend/src/pages/NewJobPage.tsx`
- `bed-annotator-web/README.md`
- `bed-annotator-web/pixi.toml`

**Responsibilities:**
- `annotation_reference.py`：定义注释库条目模型
- `0002_annotation_references.py`：创建注释库表和任务外键字段
- `schemas/annotation_reference.py`：定义注释库列表响应
- `api/annotation_references.py`：提供注释库查询接口
- `bootstrap/import_annotation.py`：导入服务器预置 GTF/GFF3
- `jobs.py`：创建任务时支持 `annotation_reference_id`
- `runner.py`：执行任务时解析预置注释文件
- `api.ts`：新增注释库查询与带进度上传
- `NewJobPage.tsx`：上传 BED + 选择注释版本

### Task 1: 建立注释库数据模型与迁移

**Files:**
- Create: `bed-annotator-web/backend/app/models/annotation_reference.py`
- Create: `bed-annotator-web/backend/alembic/versions/0002_annotation_references.py`
- Modify: `bed-annotator-web/backend/app/models/__init__.py`
- Modify: `bed-annotator-web/backend/app/models/job.py`
- Test: `bed-annotator-web/backend/tests/test_annotation_references.py`

- [ ] **Step 1: 写失败测试，约束模型字段与任务外键**

```python
from app.models.annotation_reference import AnnotationReference
from app.models.job import Job


def test_annotation_reference_model_has_expected_fields():
    assert hasattr(AnnotationReference, "name")
    assert hasattr(AnnotationReference, "species")
    assert hasattr(AnnotationReference, "genome_build")
    assert hasattr(AnnotationReference, "stored_path")
    assert hasattr(AnnotationReference, "sha256")
    assert hasattr(AnnotationReference, "is_active")


def test_job_model_has_annotation_reference_id():
    assert hasattr(Job, "annotation_reference_id")
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_annotation_references.py -v
```

Expected:
- `ModuleNotFoundError` 或 `AssertionError`
- 失败原因应是 `AnnotationReference` 尚未定义或 `annotation_reference_id` 尚未存在

- [ ] **Step 3: 实现最小模型与任务字段**

```python
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db import Base


class AnnotationReference(Base):
    __tablename__ = "annotation_references"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), unique=True, nullable=False)
    species: Mapped[str] = mapped_column(String(100), nullable=False)
    genome_build: Mapped[str] = mapped_column(String(100), nullable=False)
    source_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size: Mapped[int] = mapped_column(nullable=False)
    sha256: Mapped[str] = mapped_column(String(64), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
```

```python
annotation_reference_id: Mapped[int | None] = mapped_column(
    ForeignKey("annotation_references.id", ondelete="RESTRICT"),
    nullable=True,
)
```

- [ ] **Step 4: 补迁移文件**

```python
def upgrade() -> None:
    op.create_table(
        "annotation_references",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=200), nullable=False, unique=True),
        sa.Column("species", sa.String(length=100), nullable=False),
        sa.Column("genome_build", sa.String(length=100), nullable=False),
        sa.Column("source_filename", sa.String(length=255), nullable=False),
        sa.Column("stored_path", sa.String(length=500), nullable=False),
        sa.Column("file_size", sa.Integer(), nullable=False),
        sa.Column("sha256", sa.String(length=64), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.add_column("jobs", sa.Column("annotation_reference_id", sa.Integer(), nullable=True))
    op.create_foreign_key(
        "fk_jobs_annotation_reference_id",
        "jobs",
        "annotation_references",
        ["annotation_reference_id"],
        ["id"],
        ondelete="RESTRICT",
    )
```

- [ ] **Step 5: 运行测试，确认通过**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_annotation_references.py -v
```

Expected:
- `2 passed`

- [ ] **Step 6: 提交**

```powershell
git add bed-annotator-web/backend/app/models/annotation_reference.py bed-annotator-web/backend/app/models/__init__.py bed-annotator-web/backend/app/models/job.py bed-annotator-web/backend/alembic/versions/0002_annotation_references.py bed-annotator-web/backend/tests/test_annotation_references.py
git commit -m "feat: 添加注释库数据模型"
```

### Task 2: 实现注释库列表 API

**Files:**
- Create: `bed-annotator-web/backend/app/schemas/annotation_reference.py`
- Create: `bed-annotator-web/backend/app/api/annotation_references.py`
- Modify: `bed-annotator-web/backend/app/main.py`
- Test: `bed-annotator-web/backend/tests/test_annotation_references.py`

- [ ] **Step 1: 写失败测试，约束只返回可用注释版本**

```python
def test_list_annotation_references_returns_only_active_rows(client, db_session):
    db_session.add_all(
        [
            AnnotationReference(
                name="hg38-v1",
                species="human",
                genome_build="hg38",
                source_filename="hg38.gtf",
                stored_path="/tmp/hg38.gtf",
                file_size=123,
                sha256="a" * 64,
                is_active=True,
            ),
            AnnotationReference(
                name="mm10-v1",
                species="mouse",
                genome_build="mm10",
                source_filename="mm10.gtf",
                stored_path="/tmp/mm10.gtf",
                file_size=456,
                sha256="b" * 64,
                is_active=False,
            ),
        ]
    )
    db_session.commit()

    response = client.get("/api/annotation-references")

    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 1
    assert payload[0]["name"] == "hg38-v1"
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_annotation_references.py::test_list_annotation_references_returns_only_active_rows -v
```

Expected:
- `404` 或 `ImportError`

- [ ] **Step 3: 实现 schema 与 API**

```python
class AnnotationReferenceResponse(BaseModel):
    id: int
    name: str
    species: str
    genome_build: str
```

```python
router = APIRouter(prefix="/api/annotation-references", tags=["annotation-references"])


@router.get("", response_model=list[AnnotationReferenceResponse])
def list_annotation_references(db: Session = Depends(get_db)) -> list[AnnotationReferenceResponse]:
    statement = (
        select(AnnotationReference)
        .where(AnnotationReference.is_active.is_(True))
        .order_by(AnnotationReference.species.asc(), AnnotationReference.genome_build.asc(), AnnotationReference.name.asc())
    )
    rows = db.execute(statement).scalars().all()
    return [
        AnnotationReferenceResponse(
            id=row.id,
            name=row.name,
            species=row.species,
            genome_build=row.genome_build,
        )
        for row in rows
    ]
```

- [ ] **Step 4: 挂载 router**

```python
from app.api.annotation_references import router as annotation_references_router

app.include_router(annotation_references_router)
```

- [ ] **Step 5: 运行测试，确认通过**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_annotation_references.py::test_list_annotation_references_returns_only_active_rows -v
```

Expected:
- `1 passed`

- [ ] **Step 6: 提交**

```powershell
git add bed-annotator-web/backend/app/schemas/annotation_reference.py bed-annotator-web/backend/app/api/annotation_references.py bed-annotator-web/backend/app/main.py bed-annotator-web/backend/tests/test_annotation_references.py
git commit -m "feat: 添加注释库列表接口"
```

### Task 3: 实现注释库导入命令

**Files:**
- Create: `bed-annotator-web/backend/app/bootstrap/import_annotation.py`
- Modify: `bed-annotator-web/backend/app/config.py`
- Modify: `bed-annotator-web/pixi.toml`
- Test: `bed-annotator-web/backend/tests/test_annotation_references.py`

- [ ] **Step 1: 写失败测试，约束导入命令会复制文件并登记数据库**

```python
def test_import_annotation_creates_reference_and_copies_file(tmp_path, monkeypatch):
    source_path = tmp_path / "example.gtf"
    source_path.write_text("chr1\tsrc\tgene\t1\t10\t.\t+\t.\tgene_id \"GENE1\";\n", encoding="utf-8")

    exit_code = import_annotation(
        name="hg38-v1",
        species="human",
        genome_build="hg38",
        file_path=source_path,
    )

    assert exit_code == 0
    with SessionLocal() as session:
        row = session.execute(select(AnnotationReference).where(AnnotationReference.name == "hg38-v1")).scalar_one()
        assert Path(row.stored_path).is_file()
        assert row.source_filename == "example.gtf"
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_annotation_references.py::test_import_annotation_creates_reference_and_copies_file -v
```

Expected:
- `ImportError` 或 `NameError`

- [ ] **Step 3: 实现注释目录配置与导入函数**

```python
ANNOTATION_DIR = DATA_DIR / "annotations"
ANNOTATION_DIR.mkdir(parents=True, exist_ok=True)
```

```python
def import_annotation(name: str, species: str, genome_build: str, file_path: Path) -> int:
    if not file_path.is_file():
        raise SystemExit("annotation file does not exist")
    if file_path.suffix.lower() not in {".gtf", ".gff3", ".gff"}:
        raise SystemExit("annotation file must be .gtf, .gff3, or .gff")

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as session:
        existing = session.execute(select(AnnotationReference).where(AnnotationReference.name == name)).scalar_one_or_none()
        if existing is not None:
            raise SystemExit(f"annotation reference '{name}' already exists")

        content = file_path.read_bytes()
        sha256 = hashlib.sha256(content).hexdigest()
        row = AnnotationReference(
            name=name,
            species=species,
            genome_build=genome_build,
            source_filename=file_path.name,
            stored_path="",
            file_size=len(content),
            sha256=sha256,
            is_active=True,
        )
        session.add(row)
        session.flush()

        destination_dir = ANNOTATION_DIR / str(row.id)
        destination_dir.mkdir(parents=True, exist_ok=True)
        destination_path = destination_dir / file_path.name
        destination_path.write_bytes(content)
        row.stored_path = str(destination_path)
        session.commit()
    return 0
```

- [ ] **Step 4: 暴露命令行入口**

```python
def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True)
    parser.add_argument("--species", required=True)
    parser.add_argument("--build", required=True)
    parser.add_argument("--file", required=True)
    args = parser.parse_args()
    raise SystemExit(
        import_annotation(
            name=args.name,
            species=args.species,
            genome_build=args.build,
            file_path=Path(args.file),
        )
    )
```

```toml
annotation-import = { cmd = "python -m app.bootstrap.import_annotation", cwd = "backend" }
```

- [ ] **Step 5: 运行测试，确认通过**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_annotation_references.py::test_import_annotation_creates_reference_and_copies_file -v
```

Expected:
- `1 passed`

- [ ] **Step 6: 提交**

```powershell
git add bed-annotator-web/backend/app/bootstrap/import_annotation.py bed-annotator-web/backend/app/config.py bed-annotator-web/pixi.toml bed-annotator-web/backend/tests/test_annotation_references.py
git commit -m "feat: 添加注释库导入命令"
```

### Task 4: 改造任务创建与执行逻辑为注释库模式

**Files:**
- Modify: `bed-annotator-web/backend/app/schemas/job.py`
- Modify: `bed-annotator-web/backend/app/api/jobs.py`
- Modify: `bed-annotator-web/backend/app/jobs/runner.py`
- Modify: `bed-annotator-web/backend/tests/conftest.py`
- Modify: `bed-annotator-web/backend/tests/test_job_api.py`
- Modify: `bed-annotator-web/backend/tests/test_exporter.py`

- [ ] **Step 1: 写失败测试，约束任务创建使用 `annotation_reference_id`**

```python
def test_create_job_accepts_annotation_reference_id(authenticated_client, uploaded_bed, annotation_reference):
    response = authenticated_client.post(
        "/api/jobs",
        json={
            "bed_file_id": uploaded_bed.id,
            "annotation_reference_id": annotation_reference.id,
            "promoter_upstream": 2000,
            "promoter_downstream": 500,
        },
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["annotation_reference_id"] == annotation_reference.id
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_job_api.py::test_create_job_accepts_annotation_reference_id -v
```

Expected:
- `422` 或响应中缺少 `annotation_reference_id`

- [ ] **Step 3: 更新 schema 和 API**

```python
class JobCreateRequest(BaseModel):
    bed_file_id: int
    annotation_reference_id: int
    promoter_upstream: int
    promoter_downstream: int
```

```python
annotation_reference = db.get(AnnotationReference, payload.annotation_reference_id)
if annotation_reference is None or not annotation_reference.is_active:
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Annotation reference not found")
```

```python
job = Job(
    user_id=current_user.id,
    status=JobStatus.QUEUED,
    bed_file_id=bed_file.id,
    annotation_reference_id=annotation_reference.id,
    promoter_upstream=payload.promoter_upstream,
    promoter_downstream=payload.promoter_downstream,
)
```

- [ ] **Step 4: 更新执行器读取注释库文件**

```python
if job.annotation_reference_id is not None:
    annotation_reference = db.get(AnnotationReference, job.annotation_reference_id)
    if annotation_reference is None:
        raise RuntimeError("Annotation reference not found")
    annotation_path = Path(annotation_reference.stored_path)
else:
    annotation_path = Path(annotation_file.stored_path)
```

- [ ] **Step 5: 运行相关测试，确认通过**

Run:

```powershell
cd .\bed-annotator-web
pixi run pytest backend/tests/test_job_api.py backend/tests/test_exporter.py -v
```

Expected:
- 所有相关测试通过

- [ ] **Step 6: 提交**

```powershell
git add bed-annotator-web/backend/app/schemas/job.py bed-annotator-web/backend/app/api/jobs.py bed-annotator-web/backend/app/jobs/runner.py bed-annotator-web/backend/tests/conftest.py bed-annotator-web/backend/tests/test_job_api.py bed-annotator-web/backend/tests/test_exporter.py
git commit -m "feat: 任务支持预置注释库"
```

### Task 5: 前端改为选择注释版本

**Files:**
- Modify: `bed-annotator-web/frontend/src/lib/types.ts`
- Modify: `bed-annotator-web/frontend/src/lib/api.ts`
- Modify: `bed-annotator-web/frontend/src/pages/NewJobPage.tsx`

- [ ] **Step 1: 写失败测试或最小断言，约束前端加载注释版本列表**

```ts
export type AnnotationReference = {
  id: number;
  name: string;
  species: string;
  genome_build: string;
};
```

```ts
export async function listAnnotationReferences(): Promise<AnnotationReference[]> {
  return request<AnnotationReference[]>("/api/annotation-references");
}
```

- [ ] **Step 2: 运行前端构建，确认当前还未接入时失败或缺类型**

Run:

```powershell
cd .\bed-annotator-web
pixi run frontend-build
```

Expected:
- 如果先改页面再构建，应出现缺少字段或缺少函数的错误

- [ ] **Step 3: 更新新建任务页为“上传 BED + 选择注释版本”**

```tsx
const [annotationReferences, setAnnotationReferences] = useState<AnnotationReference[]>([]);
const [selectedAnnotationId, setSelectedAnnotationId] = useState("");

useEffect(() => {
  void (async () => {
    try {
      setAnnotationReferences(await listAnnotationReferences());
    } catch {
      setError("\u6ce8\u91ca\u7248\u672c\u5217\u8868\u52a0\u8f7d\u5931\u8d25\u3002");
    }
  })();
}, []);
```

```tsx
<label>
  <span>{"\u6ce8\u91ca\u7248\u672c"}</span>
  <select value={selectedAnnotationId} onChange={(event) => setSelectedAnnotationId(event.target.value)}>
    <option value="">{"\u8bf7\u9009\u62e9\u6ce8\u91ca\u7248\u672c"}</option>
    {annotationReferences.map((item) => (
      <option key={item.id} value={item.id}>
        {`${item.name} (${item.species}, ${item.genome_build})`}
      </option>
    ))}
  </select>
</label>
```

- [ ] **Step 4: 创建任务时传递 `annotation_reference_id`**

```tsx
const job = await createJob({
  bed_file_id: uploadedBed.id,
  annotation_reference_id: Number(selectedAnnotationId),
  promoter_upstream: upstream,
  promoter_downstream: downstream,
});
```

- [ ] **Step 5: 运行前端构建，确认通过**

Run:

```powershell
cd .\bed-annotator-web
pixi run frontend-build
```

Expected:
- 构建通过

- [ ] **Step 6: 提交**

```powershell
git add bed-annotator-web/frontend/src/lib/types.ts bed-annotator-web/frontend/src/lib/api.ts bed-annotator-web/frontend/src/pages/NewJobPage.tsx
git commit -m "feat: 前端支持选择注释版本"
```

### Task 6: 为 BED 上传增加进度条

**Files:**
- Modify: `bed-annotator-web/frontend/src/lib/api.ts`
- Modify: `bed-annotator-web/frontend/src/pages/NewJobPage.tsx`

- [ ] **Step 1: 写最小进度接口约束**

```ts
export async function uploadFileWithProgress(
  kind: FileKind,
  file: File,
  onProgress: (percent: number) => void,
): Promise<UploadedFile> {
  // implementation
}
```

- [ ] **Step 2: 运行前端构建，确认当前未实现时报错**

Run:

```powershell
cd .\bed-annotator-web
pixi run frontend-build
```

Expected:
- 缺少函数实现或页面调用时报错

- [ ] **Step 3: 用 `XMLHttpRequest` 实现带进度上传**

```ts
export async function uploadFileWithProgress(
  kind: FileKind,
  file: File,
  onProgress: (percent: number) => void,
): Promise<UploadedFile> {
  return await new Promise<UploadedFile>((resolve, reject) => {
    const formData = new FormData();
    formData.append("kind", kind);
    formData.append("file", file);

    const request = new XMLHttpRequest();
    request.open("POST", `${API_BASE}/api/files/upload`);
    request.withCredentials = true;
    request.upload.onprogress = (event) => {
      if (!event.lengthComputable) return;
      onProgress(Math.round((event.loaded / event.total) * 100));
    };
    request.onload = () => {
      if (request.status >= 200 && request.status < 300) {
        resolve(JSON.parse(request.responseText) as UploadedFile);
        return;
      }
      reject(new ApiError(`Request failed with status ${request.status}`, request.status));
    };
    request.onerror = () => reject(new ApiError("Upload failed", 0));
    request.send(formData);
  });
}
```

- [ ] **Step 4: 在页面展示进度条**

```tsx
const [uploadProgress, setUploadProgress] = useState<number | null>(null);
```

```tsx
const uploadedBed = await uploadFileWithProgress("bed", bedFile, setUploadProgress);
```

```tsx
{uploadProgress !== null ? <p className="lede">{`\u4e0a\u4f20\u8fdb\u5ea6\uff1a${uploadProgress}%`}</p> : null}
```

- [ ] **Step 5: 运行前端构建，确认通过**

Run:

```powershell
cd .\bed-annotator-web
pixi run frontend-build
```

Expected:
- 构建通过

- [ ] **Step 6: 提交**

```powershell
git add bed-annotator-web/frontend/src/lib/api.ts bed-annotator-web/frontend/src/pages/NewJobPage.tsx
git commit -m "feat: 添加bed上传进度条"
```

### Task 7: 文档补齐与最终验证

**Files:**
- Modify: `bed-annotator-web/README.md`
- Test: `bed-annotator-web/backend/tests/test_annotation_references.py`
- Test: `bed-annotator-web/backend/tests/test_job_api.py`
- Test: `bed-annotator-web/frontend/src/**/*`

- [ ] **Step 1: 更新 README 的使用路径**

```markdown
## 注释库导入

```bash
pixi run annotation-import --name hg38-gencode-v46 --species human --build hg38 --file /data/hg38.gtf
```

## 创建任务

1. 上传 BED
2. 选择注释版本
3. 查看上传进度
4. 提交任务
```

- [ ] **Step 2: 运行后端完整测试**

Run:

```powershell
cd .\bed-annotator-web
pixi run backend-test
```

Expected:
- 所有后端测试通过

- [ ] **Step 3: 运行前端构建**

Run:

```powershell
cd .\bed-annotator-web
pixi run frontend-build
```

Expected:
- 前端构建通过

- [ ] **Step 4: 运行聚合验证**

Run:

```powershell
cd .\bed-annotator-web
pixi run test
```

Expected:
- 聚合验证通过

- [ ] **Step 5: 提交**

```powershell
git add bed-annotator-web/README.md
git commit -m "chore: 补齐注释库与上传进度文档"
```

## 自检

- **Spec coverage:** 已覆盖注释库模型、导入命令、列表 API、任务新建改造、执行器读取注释库、前端注释版本选择、BED 上传进度条、README 更新和验证要求。
- **Placeholder scan:** 无 `TODO`、`TBD`、`implement later` 等占位内容。
- **Type consistency:** 全文统一使用 `annotation_reference_id`、`AnnotationReference`、`listAnnotationReferences`、`uploadFileWithProgress`，与任务间命名保持一致。
