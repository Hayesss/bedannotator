type FileUploadFieldProps = {
  label: string;
  accept?: string;
  file: File | null;
  onChange: (file: File | null) => void;
};

export function FileUploadField({ label, accept, file, onChange }: FileUploadFieldProps) {
  return (
    <label className="file-field">
      <span>{label}</span>
      <input
        type="file"
        accept={accept}
        onChange={(event) => onChange(event.target.files?.[0] ?? null)}
      />
      <strong>{file ? file.name : "\u5c1a\u672a\u9009\u62e9\u6587\u4ef6"}</strong>
    </label>
  );
}
