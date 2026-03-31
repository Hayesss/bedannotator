import { useEffect, useState } from "react";
import { JobTable } from "../components/JobTable";
import { listJobs } from "../lib/api";
import type { JobRecord } from "../lib/types";
import { useSession } from "../lib/session";
import { useRouter } from "../router";

export function JobsPage() {
  const { currentUser, logout } = useSession();
  const { navigate } = useRouter();
  const [jobs, setJobs] = useState<JobRecord[]>([]);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    void (async () => {
      try {
        setJobs(await listJobs());
      } catch {
        setError("\u4efb\u52a1\u5217\u8868\u52a0\u8f7d\u5931\u8d25\uff0c\u8bf7\u5237\u65b0\u540e\u91cd\u8bd5\u3002");
      }
    })();
  }, []);

  return (
    <main className="page-shell">
      <section className="page-header">
        <div>
          <p className="eyebrow">BED Annotator Web</p>
          <h1>{"\u4efb\u52a1\u5217\u8868"}</h1>
          <p className="lede">{`\u5f53\u524d\u767b\u5f55\u7528\u6237\uff1a${currentUser?.username ?? "-"}`}</p>
        </div>
        <div className="page-actions">
          <button type="button" onClick={() => navigate("/jobs/new")}>
            {"\u65b0\u5efa\u4efb\u52a1"}
          </button>
          <button
            type="button"
            className="secondary-button"
            onClick={() => {
              void logout().then(() => navigate("/login"));
            }}
          >
            {"\u9000\u51fa\u767b\u5f55"}
          </button>
        </div>
      </section>
      {error ? <p className="form-error">{error}</p> : null}
      <JobTable jobs={jobs} onOpen={(jobId) => navigate(`/jobs/${jobId}`)} />
    </main>
  );
}
