from __future__ import annotations

from pathlib import Path

from app.annotation.models import PeakAnnotation


def test_export_writes_detail_and_summary_tables(tmp_path: Path) -> None:
    from app.annotation.exporter import export_annotation_tables

    detail_path, summary_path = export_annotation_tables(
        output_dir=tmp_path,
        annotations=[
            PeakAnnotation(
                chrom="chr1",
                start=99,
                end=120,
                peak_name="peak1",
                region_class="Promoter",
                nearest_gene_id="GENE1",
                nearest_gene_name="Alpha",
                nearest_gene_strand="+",
                distance_to_tss=0,
                overlapping_gene_count=1,
            ),
            PeakAnnotation(
                chrom="chr1",
                start=1200,
                end=1210,
                peak_name="peak2",
                region_class="Intron",
                nearest_gene_id="GENE1",
                nearest_gene_name="Alpha",
                nearest_gene_strand="+",
                distance_to_tss=1101,
                overlapping_gene_count=1,
            ),
        ],
    )

    assert detail_path.exists()
    assert summary_path.exists()
    assert "region_class" in detail_path.read_text(encoding="utf-8")
    assert "Promoter" in summary_path.read_text(encoding="utf-8")

