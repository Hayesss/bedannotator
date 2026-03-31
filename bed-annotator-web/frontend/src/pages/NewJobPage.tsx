import { useEffect, useState, type FormEvent } from "react";
import { FileUploadField } from "../components/FileUploadField";
import { createJob, listAnnotationReferences, uploadFileWithProgress } from "../lib/api";
import type { AnnotationReference } from "../lib/types";
import { useRouter } from "../router";

export function NewJobPage() {
  const { navigate } = useRouter();
  const [bedFile, setBedFile] = useState<File | null>(null);
  const [annotationReferences, setAnnotationReferences] = useState<AnnotationReference[]>([]);
  const [selectedAnnotationId, setSelectedAnnotationId] = useState("");
  const [promoterUpstream, setPromoterUpstream] = useState("2000");
  const [promoterDownstream, setPromoterDownstream] = useState("500");
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [uploadProgress, setUploadProgress] = useState<number | null>(null);

  useEffect(() => {
    let isActive = true;

    void (async () => {
      try {
        const rows = await listAnnotationReferences();
        if (isActive) {
          setAnnotationReferences(rows);
        }
      } catch {
        if (isActive) {
          setError("\u6ce8\u91ca\u7248\u672c\u5217\u8868\u52a0\u8f7d\u5931\u8d25\u3002");
        }
      }
    })();

    return () => {
      isActive = false;
    };
  }, []);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (bedFile === null) {
      setError("\u8bf7\u5148\u9009\u62e9 BED \u6587\u4ef6\u3002");
      return;
    }

    if (selectedAnnotationId === "") {
      setError("\u8bf7\u5148\u9009\u62e9\u6ce8\u91ca\u7248\u672c\u3002");
      return;
    }

    const upstream = Number(promoterUpstream);
    const downstream = Number(promoterDownstream);
    if (!Number.isFinite(upstream) || upstream < 0 || !Number.isFinite(downstream) || downstream < 0) {
      setError("\u542f\u52a8\u5b50\u7a97\u53e3\u5fc5\u987b\u662f\u5927\u4e8e\u7b49\u4e8e 0 \u7684\u6570\u5b57\u3002");
      return;
    }

    setError(null);
    setUploadProgress(0);
    setIsSubmitting(true);
    try {
      const uploadedBed = await uploadFileWithProgress("bed", bedFile, setUploadProgress);
      const job = await createJob({
        bed_file_id: uploadedBed.id,
        annotation_reference_id: Number(selectedAnnotationId),
        promoter_upstream: upstream,
        promoter_downstream: downstream,
      });
      navigate(`/jobs/${job.id}`);
    } catch {
      setError("\u4efb\u52a1\u521b\u5efa\u5931\u8d25\uff0c\u8bf7\u68c0\u67e5\u6587\u4ef6\u540e\u91cd\u8bd5\u3002");
    } finally {
      setUploadProgress(null);
      setIsSubmitting(false);
    }
  }

  return (
    <main className="page-shell">
      <section className="page-header">
        <div>
          <p className="eyebrow">BED Annotator Web</p>
          <h1>{"\u65b0\u5efa\u4efb\u52a1"}</h1>
          <p className="lede">
            {"\u9009\u62e9 BED \u6587\u4ef6\u4e0e\u670d\u52a1\u5668\u9884\u7f6e\u7684\u6ce8\u91ca\u7248\u672c\uff0c\u63d0\u4ea4\u540e\u4f1a\u5148\u4e0a\u4f20 BED\uff0c\u518d\u521b\u5efa\u4efb\u52a1\u3002"}
          </p>
        </div>
        <div className="page-actions">
          <button type="button" className="secondary-button" onClick={() => navigate("/jobs")}>
            {"\u8fd4\u56de\u5217\u8868"}
          </button>
        </div>
      </section>
      <section className="panel">
        <form className="stack-form" onSubmit={handleSubmit}>
          <FileUploadField label={"BED \u6587\u4ef6"} accept=".bed,.tsv,.txt" file={bedFile} onChange={setBedFile} />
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
          <div className="two-column">
            <label>
              <span>{"Promoter \u4e0a\u6e38"}</span>
              <input
                type="number"
                min="0"
                value={promoterUpstream}
                onChange={(event) => setPromoterUpstream(event.target.value)}
              />
            </label>
            <label>
              <span>{"Promoter \u4e0b\u6e38"}</span>
              <input
                type="number"
                min="0"
                value={promoterDownstream}
                onChange={(event) => setPromoterDownstream(event.target.value)}
              />
            </label>
          </div>
          {uploadProgress !== null ? <p className="lede">{`\u4e0a\u4f20\u8fdb\u5ea6\uff1a${uploadProgress}%`}</p> : null}
          {error ? <p className="form-error">{error}</p> : null}
          <button type="submit" disabled={isSubmitting}>
            {isSubmitting ? "\u63d0\u4ea4\u4e2d..." : "\u63d0\u4ea4\u5e76\u521b\u5efa\u4efb\u52a1"}
          </button>
        </form>
      </section>
    </main>
  );
}
