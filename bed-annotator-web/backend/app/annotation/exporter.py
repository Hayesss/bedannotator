from __future__ import annotations

from collections import Counter
from pathlib import Path

from app.annotation.models import PeakAnnotation


DETAIL_HEADERS = [
    "chrom",
    "start",
    "end",
    "peak_name",
    "region_class",
    "nearest_gene_id",
    "nearest_gene_name",
    "nearest_gene_strand",
    "distance_to_tss",
    "overlapping_gene_count",
]


def export_annotation_tables(output_dir: Path, annotations: list[PeakAnnotation]) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    detail_path = output_dir / "annotation_detail.tsv"
    summary_path = output_dir / "annotation_summary.tsv"

    _write_detail_table(detail_path, annotations)
    _write_summary_table(summary_path, annotations)
    return detail_path, summary_path


def _write_detail_table(path: Path, annotations: list[PeakAnnotation]) -> None:
    lines = ["\t".join(DETAIL_HEADERS)]
    for item in annotations:
        lines.append(
            "\t".join(
                [
                    item.chrom,
                    str(item.start),
                    str(item.end),
                    item.peak_name or "",
                    item.region_class,
                    item.nearest_gene_id or "",
                    item.nearest_gene_name or "",
                    item.nearest_gene_strand or "",
                    "" if item.distance_to_tss is None else str(item.distance_to_tss),
                    str(item.overlapping_gene_count),
                ]
            )
        )

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _write_summary_table(path: Path, annotations: list[PeakAnnotation]) -> None:
    counts = Counter(item.region_class for item in annotations)
    total = len(annotations) or 1
    lines = ["region_class\tpeak_count\tfraction"]
    for region_class in ("Promoter", "Exon", "Intron", "Intergenic"):
        peak_count = counts.get(region_class, 0)
        fraction = peak_count / total if annotations else 0
        lines.append(f"{region_class}\t{peak_count}\t{fraction:.6f}")

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
