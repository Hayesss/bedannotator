export type UserSession = {
  id: number;
  username: string;
};

export type FileKind = "bed" | "annotation" | "result" | "summary";

export type UploadedFile = {
  id: number;
  kind: FileKind;
  original_name: string;
  stored_path: string;
  size_bytes: number;
  sha256: string;
};

export type AnnotationReference = {
  id: number;
  name: string;
  species: string;
  genome_build: string;
};

export type JobRecord = {
  id: number;
  status: string;
  bed_file_id: number | null;
  annotation_reference_id: number | null;
  annotation_file_id: number | null;
  result_file_id: number | null;
  summary_file_id: number | null;
  promoter_upstream: number;
  promoter_downstream: number;
  error_message: string | null;
};

export type JobPreview = {
  job_id: number;
  rows: Array<Record<string, string>>;
};

export type JobCreateInput = {
  bed_file_id: number;
  annotation_reference_id: number;
  promoter_upstream: number;
  promoter_downstream: number;
};
