import type { JobRecord } from "../lib/types";

type JobTableProps = {
  jobs: JobRecord[];
  onOpen: (jobId: number) => void;
};

export function JobTable({ jobs, onOpen }: JobTableProps) {
  if (jobs.length === 0) {
    return <p className="empty-state">{"\u5f53\u524d\u8fd8\u6ca1\u6709\u4efb\u52a1\uff0c\u5148\u53bb\u521b\u5efa\u4e00\u4e2a\u65b0\u4efb\u52a1\u3002"}</p>;
  }

  return (
    <div className="table-card">
      <table className="data-table">
        <thead>
          <tr>
            <th>ID</th>
            <th>{"\u72b6\u6001"}</th>
            <th>BED</th>
            <th>{"\u6ce8\u91ca\u6587\u4ef6"}</th>
            <th>{"\u542f\u52a8\u5b50\u7a97\u53e3"}</th>
            <th>{"\u64cd\u4f5c"}</th>
          </tr>
        </thead>
        <tbody>
          {jobs.map((job) => (
            <tr key={job.id}>
              <td>{job.id}</td>
              <td>{job.status}</td>
              <td>{job.bed_file_id ?? "-"}</td>
              <td>{job.annotation_file_id ?? "-"}</td>
              <td>
                -{job.promoter_upstream} / +{job.promoter_downstream}
              </td>
              <td>
                <button type="button" className="text-button" onClick={() => onOpen(job.id)}>
                  {"\u67e5\u770b\u8be6\u60c5"}
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
