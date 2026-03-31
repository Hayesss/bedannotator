type JobPreviewTableProps = {
  rows: Array<Record<string, string>>;
};

export function JobPreviewTable({ rows }: JobPreviewTableProps) {
  if (rows.length === 0) {
    return <p className="empty-state">{"\u5f53\u524d\u6ca1\u6709\u53ef\u9884\u89c8\u7684\u7ed3\u679c\u884c\u3002"}</p>;
  }

  const columns = Object.keys(rows[0]);

  return (
    <div className="table-card">
      <table className="data-table">
        <thead>
          <tr>
            {columns.map((column) => (
              <th key={column}>{column}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((row, rowIndex) => (
            <tr key={rowIndex}>
              {columns.map((column) => (
                <td key={`${rowIndex}-${column}`}>{row[column]}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
