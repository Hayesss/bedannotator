import { useState, type FormEvent } from "react";
import { FileUploadField } from "../components/FileUploadField";
import { createJob, uploadFile } from "../lib/api";
import { useRouter } from "../router";

export function NewJobPage() {
  const { navigate } = useRouter();
  const [bedFile, setBedFile] = useState<File | null>(null);
  const [annotationFile, setAnnotationFile] = useState<File | null>(null);
  const [promoterUpstream, setPromoterUpstream] = useState("2000");
  const [promoterDownstream, setPromoterDownstream] = useState("500");
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (bedFile === null || annotationFile === null) {
      setError("\u8bf7\u5148\u9009\u62e9 BED \u4e0e GTF/GFF3 \u6587\u4ef6\u3002");
      return;
    }

    const upstream = Number(promoterUpstream);
    const downstream = Number(promoterDownstream);
    if (!Number.isFinite(upstream) || upstream < 0 || !Number.isFinite(downstream) || downstream < 0) {
      setError("\u542f\u52a8\u5b50\u7a97\u53e3\u5fc5\u987b\u662f\u5927\u4e8e\u7b49\u4e8e 0 \u7684\u6570\u5b57\u3002");
      return;
    }

    setError(null);
    setIsSubmitting(true);
    try {
      const uploadedBed = await uploadFile("bed", bedFile);
      const uploadedAnnotation = await uploadFile("annotation", annotationFile);
      const job = await createJob({
        bed_file_id: uploadedBed.id,
        annotation_file_id: uploadedAnnotation.id,
        promoter_upstream: upstream,
        promoter_downstream: downstream,
      });
      navigate(`/jobs/${job.id}`);
    } catch {
      setError("\u4efb\u52a1\u521b\u5efa\u5931\u8d25\uff0c\u8bf7\u68c0\u67e5\u6587\u4ef6\u540e\u91cd\u8bd5\u3002");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="page-shell">
      <section className="page-header">
        <div>
          <p className="eyebrow">BED Annotator Web</p>
          <h1>{"\u65b0\u5efa\u4efb\u52a1"}</h1>
          <p className="lede">{"\u5728\u540c\u4e00\u9875\u9762\u9009\u62e9 BED \u4e0e GTF/GFF3 \u6587\u4ef6\uff0c\u63d0\u4ea4\u540e\u524d\u7aef\u4f1a\u5148\u4e0a\u4f20\u6587\u4ef6\uff0c\u518d\u521b\u5efa\u4efb\u52a1\u3002"}</p>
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
          <FileUploadField
            label={"GTF / GFF3 \u6587\u4ef6"}
            accept=".gtf,.gff3,.gff,.txt"
            file={annotationFile}
            onChange={setAnnotationFile}
          />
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
          {error ? <p className="form-error">{error}</p> : null}
          <button type="submit" disabled={isSubmitting}>
            {isSubmitting ? "\u63d0\u4ea4\u4e2d..." : "\u63d0\u4ea4\u5e76\u521b\u5efa\u4efb\u52a1"}
          </button>
        </form>
      </section>
    </main>
  );
}
