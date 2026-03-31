# BED Annotator Web Design

**Date:** 2026-03-29

**Goal:** Build a locally or intranet-deployed web application that lets authenticated users upload a BED file and a GTF/GFF3 file, run annotation on the server, and retain both source files and generated outputs for later review and download.

## 1. Scope

This design replaces the earlier desktop-first Tauri direction with a browser-based application.

### In Scope

- Username/password login
- User-isolated task history
- Upload of one BED file per task
- Upload of one GTF or GFF3 annotation file per task
- Server-side annotation processing
- Retention of original uploaded files
- Retention of generated result files
- Task list and task detail views
- Result preview in the browser
- Download of original input files and generated outputs
- Region classification:
  - `Promoter`
  - `Exon`
  - `Intron`
  - `Intergenic`
- Nearest-gene annotation based on absolute TSS distance

### Out of Scope for First Release

- Batch submission of multiple BED files
- Public internet deployment concerns
- Admin dashboard
- Multi-tenant organization model
- Shared projects between users
- Advanced charting or genome-browser-style visualization
- Queue infrastructure such as Celery or Redis
- Object storage backends

## 2. Product Definition

The application is a small internal web service for genomics annotation workflows. A user logs in through the browser, uploads a BED file and a GTF/GFF3 file, configures promoter window parameters, submits a task, and later returns to inspect or download the outputs.

The service is intended for trusted local or intranet environments. It requires user separation, but not enterprise-grade identity integration in the first release.

## 3. Architecture

### Frontend

- React
- Browser-based login and task management UI
- Upload flows for BED and GTF/GFF3 files
- Task list and detail pages
- Result preview and download links

### Backend

- FastAPI
- Authentication and session handling
- File upload and file download endpoints
- Task creation and task status endpoints
- Annotation execution pipeline
- Result export and preview endpoints

### Database

- SQLite
- Stores users, jobs, file metadata, and session-related application state

### File Storage

- Local filesystem storage
- Separate directories for uploads and generated outputs
- Files retained after job completion

## 4. Deployment Model

The first release targets:

- Local deployment on a single machine
- Intranet deployment on a single internal host
- Single-instance application runtime

Recommended runtime model:

- FastAPI backend via `uvicorn`
- React frontend built into static assets and served by the backend or a simple local static server
- SQLite file on local disk
- Storage directories on local disk

This keeps deployment simple and avoids introducing infrastructure that is not required for the stated use case.

## 5. User and Access Model

### Authentication

Authentication uses local username/password accounts.

Recommended implementation:

- Passwords stored as password hashes
- Cookie-based authenticated session
- Session lifetime configurable in app settings

JWT is intentionally not the default choice here. For a local or intranet tool with browser usage, server-side session handling is simpler and reduces unnecessary token-management complexity.

### Authorization

Permissions are intentionally strict and simple:

- A user can see only their own jobs
- A user can download only their own uploaded files
- A user can download only outputs generated from their own jobs
- A user cannot inspect another user's task details, previews, or errors

No administrator role is included in the first release.

## 6. Data Model

### `users`

Purpose: local application accounts.

Fields:

- `id`
- `username`
- `password_hash`
- `is_active`
- `created_at`

### `files`

Purpose: track uploaded and generated files uniformly.

Fields:

- `id`
- `user_id`
- `kind`
- `original_name`
- `stored_path`
- `size_bytes`
- `sha256`
- `created_at`

Allowed `kind` values:

- `bed`
- `annotation`
- `result`
- `summary`

### `jobs`

Purpose: track annotation jobs and their status.

Fields:

- `id`
- `user_id`
- `status`
- `bed_file_id`
- `annotation_file_id`
- `result_file_id`
- `summary_file_id`
- `promoter_upstream`
- `promoter_downstream`
- `error_message`
- `created_at`
- `started_at`
- `finished_at`

Allowed `status` values:

- `queued`
- `running`
- `succeeded`
- `failed`

## 7. File Storage Layout

Recommended layout:

- `storage/uploads/<user_id>/...`
- `storage/results/<user_id>/<job_id>/...`

Stored artifacts:

- uploaded BED file
- uploaded GTF/GFF3 file
- annotation result table
- summary table

Reasons for this structure:

- clear user-level isolation
- simple cleanup and backup strategy
- no dependency on external storage services
- easy future migration to object storage if needed

## 8. Annotation Rules

### Inputs

- one BED file
- one GTF or GFF3 file
- promoter window parameters

### Classification Rules

Each peak receives one primary region class:

- `Promoter`
- `Exon`
- `Intron`
- `Intergenic`

Default promoter window:

- upstream: `2000 bp`
- downstream: `500 bp`

Promoter is interpreted relative to TSS.

### Precedence

If multiple labels are possible, the output uses this precedence:

`Promoter > Exon > Intron > Intergenic`

This avoids ambiguous multi-label output in the first release.

### Nearest Gene

Nearest gene is determined by absolute distance to TSS.

This nearest-gene calculation is always produced, including for intergenic peaks.

## 9. Output Files

### Annotation Detail Table

Recommended columns:

- `chrom`
- `start`
- `end`
- `peak_name`
- `region_class`
- `nearest_gene_id`
- `nearest_gene_name`
- `nearest_gene_strand`
- `distance_to_tss`
- `overlapping_gene_count`

### Summary Table

Recommended columns:

- `region_class`
- `peak_count`
- `fraction`

Output format should default to TSV to avoid ambiguity with comma-containing text values.

## 10. Backend Processing Flow

### Upload Flow

1. User uploads BED file
2. Backend stores file on disk
3. Backend creates a `files` row of kind `bed`
4. User uploads GTF/GFF3 file
5. Backend stores file on disk
6. Backend creates a `files` row of kind `annotation`

### Job Flow

1. User submits a job request referencing uploaded file IDs and promoter parameters
2. Backend creates a `jobs` row with status `queued`
3. Background processing begins and sets status to `running`
4. Backend parses BED and GTF/GFF3
5. Backend computes nearest gene and region class per peak
6. Backend writes the detail table and summary table to disk
7. Backend creates `files` rows for result artifacts
8. Backend updates the job to `succeeded`
9. If processing fails, backend writes a human-readable error and updates the job to `failed`

### Async Strategy

First release uses simple in-process background execution:

- FastAPI background tasks, or
- a local thread pool / worker abstraction inside the application process

This is sufficient for the stated local or intranet scope and keeps deployment simple.

Dedicated job infrastructure is intentionally deferred.

## 11. Frontend Pages

### `/login`

- username/password form
- login failure feedback

### `/jobs`

- current user's jobs
- status
- created time
- source filenames
- key parameters

### `/jobs/new`

- upload BED file
- upload GTF/GFF3 file
- configure promoter window
- submit job

### `/jobs/:id`

- job status
- error message if failed
- metadata about source files
- preview of annotation results
- summary counts
- download links for:
  - BED input
  - GTF/GFF3 input
  - detail result
  - summary result

## 12. API Surface

Minimum API set:

### Authentication

- `POST /api/auth/login`
- `POST /api/auth/logout`
- `GET /api/auth/me`

### File Management

- `POST /api/files/upload`
- `GET /api/files/{file_id}/download`

### Job Management

- `POST /api/jobs`
- `GET /api/jobs`
- `GET /api/jobs/{job_id}`
- `GET /api/jobs/{job_id}/preview`

This API set is sufficient for the first release UI.

## 13. Validation and Error Handling

The backend must return or record clear errors for at least these cases:

- BED file has fewer than three columns
- BED interval has invalid coordinates
- GTF/GFF3 parsing fails
- required annotation attributes are missing
- BED and annotation chromosome naming are incompatible
- empty uploaded file
- file exceeds configured upload limit
- unauthorized access to another user's file or job

Failures during processing must be written into `jobs.error_message` and surfaced in the task detail UI.

## 14. Testing Requirements

First release test coverage must include:

- password hashing and login flow
- session-protected endpoints
- upload authorization
- file download authorization
- BED parsing
- GTF parsing
- GFF3 parsing
- nearest-gene selection
- region classification precedence
- result export generation
- job lifecycle transitions
- task detail and preview access control

## 15. Implementation Constraints

- Keep the first release to one BED file per job
- Keep the first release to one primary region class per peak
- Retain files on disk after job completion
- Avoid introducing external infrastructure unless strictly required
- Prefer explicit, inspectable local state over hidden framework magic

## 16. Migration Considerations

The design intentionally leaves room for later upgrades:

- SQLite to PostgreSQL
- local background jobs to external queue workers
- local disk storage to object storage
- single-user isolation to richer organization/team models

These upgrades should not require changing the user-visible contract of the first release.

## 17. Final Design Decision

The approved implementation direction is:

- frontend: React
- backend: FastAPI
- persistence: SQLite
- file retention: local filesystem
- processing: server-side
- deployment: local or intranet
- authentication: simple username/password with session-based access control

This is the minimum architecture that satisfies the confirmed requirements without introducing unnecessary infrastructure.
