import { useEffect, useState } from "react";
import { JobPreviewTable } from "../components/JobPreviewTable";
import { ApiError, getJob, getJobPreview } from "../lib/api";
import type { JobPreview, JobRecord } from "../lib/types";
import { useRouter } from "../router";

export function JobDetailPage({ jobId }: { jobId: number }) {
  const { navigate } = useRouter();
  const [job, setJob] = useState<JobRecord | null>(null);
  const [preview, setPreview] = useState<JobPreview | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [previewError, setPreviewError] = useState<string | null>(null);

  useEffect(() => {
    void (async () => {
      try {
        setPreview(null);
        setPreviewError(null);
        const currentJob = await getJob(jobId);
        setJob(currentJob);
        if (currentJob.result_file_id !== null) {
          try {
            setPreview(await getJobPreview(jobId));
          } catch (previewCause) {
            if (previewCause instanceof ApiError) {
              setPreviewError(previewCause.message);
            } else {
              setPreviewError("\u7ed3\u679c\u9884\u89c8\u52a0\u8f7d\u5931\u8d25\u3002");
            }
            setPreview(null);
          }
        } else {
          setPreview(null);
        }
      } catch (cause) {
        if (cause instanceof ApiError) {
          setError(cause.message);
        } else {
          setError("\u4efb\u52a1\u8be6\u60c5\u52a0\u8f7d\u5931\u8d25\u3002");
        }
      }
    })();
  }, [jobId]);

  if (error) {
    return (
      <main className="page-shell">
        <section className="panel">
          <p className="form-error">{error}</p>
        </section>
      </main>
    );
  }

  if (job === null) {
    return (
      <main className="page-shell">
        <section className="panel">
          <p className="lede">{"\u4efb\u52a1\u8be6\u60c5\u52a0\u8f7d\u4e2d..."}</p>
        </section>
      </main>
    );
  }

  return (
    <main className="page-shell">
      <section className="page-header">
        <div>
          <p className="eyebrow">BED Annotator Web</p>
          <h1>{`\u4efb\u52a1 #${job.id}`}</h1>
          <p className="lede">{`\u5f53\u524d\u72b6\u6001\uff1a${job.status}`}</p>
        </div>
        <div className="page-actions">
          <button type="button" className="secondary-button" onClick={() => navigate("/jobs")}>
            {"\u8fd4\u56de\u5217\u8868"}
          </button>
        </div>
      </section>
      <section className="panel">
        <div className="detail-grid">
          <div>
            <strong>{"BED \u6587\u4ef6 ID"}</strong>
            <p>{job.bed_file_id ?? "-"}</p>
          </div>
          <div>
            <strong>{"\u6ce8\u91ca\u6587\u4ef6 ID"}</strong>
            <p>{job.annotation_file_id ?? "-"}</p>
          </div>
          <div>
            <strong>{"Promoter \u7a97\u53e3"}</strong>
            <p>
              -{job.promoter_upstream} / +{job.promoter_downstream}
            </p>
          </div>
          <div>
            <strong>{"\u7ed3\u679c\u6587\u4ef6 ID"}</strong>
            <p>{job.result_file_id ?? "\u5c1a\u672a\u751f\u6210"}</p>
          </div>
        </div>
        {job.error_message ? <p className="form-error">{job.error_message}</p> : null}
      </section>
      <section className="panel">
        <h2>{"\u7ed3\u679c\u9884\u89c8"}</h2>
        {previewError ? <p className="form-error">{previewError}</p> : null}
        <JobPreviewTable rows={preview?.rows ?? []} />
      </section>
    </main>
  );
}
