from __future__ import annotations

from app.annotation.models import ExonRecord, GeneRecord, PeakRecord


def test_promoter_priority_is_higher_than_exon_and_intron() -> None:
    from app.annotation.classifier import classify_peak
    from app.annotation.index import AnnotationIndex

    genes = [
        GeneRecord(
            gene_id="GENE1",
            gene_name="Alpha",
            chrom="chr1",
            start=99,
            end=300,
            strand="+",
            exons=[ExonRecord(start=99, end=150), ExonRecord(start=200, end=250)],
        )
    ]
    peak = PeakRecord(chrom="chr1", start=99, end=120, name="peak1")

    result = classify_peak(
        peak=peak,
        index=AnnotationIndex.from_genes(genes),
        promoter_upstream=2000,
        promoter_downstream=500,
    )

    assert result.region_class == "Promoter"
    assert result.nearest_gene_id == "GENE1"
    assert result.distance_to_tss == 0


def test_intergenic_peak_still_reports_nearest_gene() -> None:
    from app.annotation.classifier import classify_peak
    from app.annotation.index import AnnotationIndex

    genes = [
        GeneRecord(
            gene_id="GENE1",
            gene_name="Alpha",
            chrom="chr1",
            start=99,
            end=300,
            strand="+",
            exons=[ExonRecord(start=99, end=150)],
        )
    ]
    peak = PeakRecord(chrom="chr1", start=1000, end=1010, name="peak2")

    result = classify_peak(
        peak=peak,
        index=AnnotationIndex.from_genes(genes),
        promoter_upstream=2000,
        promoter_downstream=500,
    )

    assert result.region_class == "Intergenic"
    assert result.nearest_gene_id == "GENE1"
    assert result.distance_to_tss > 0


def test_negative_strand_promoter_includes_upstream_boundary() -> None:
    from app.annotation.classifier import classify_peak
    from app.annotation.index import AnnotationIndex

    genes = [
        GeneRecord(
            gene_id="GENE2",
            gene_name="Beta",
            chrom="chr1",
            start=99,
            end=300,
            strand="-",
            exons=[ExonRecord(start=250, end=300)],
        )
    ]
    peak = PeakRecord(chrom="chr1", start=2299, end=2300, name="peak3")

    result = classify_peak(
        peak=peak,
        index=AnnotationIndex.from_genes(genes),
        promoter_upstream=2000,
        promoter_downstream=500,
    )

    assert result.region_class == "Promoter"
    assert result.distance_to_tss == 2000


def test_exonic_peak_outside_promoter_is_classified_as_exon() -> None:
    from app.annotation.classifier import classify_peak
    from app.annotation.index import AnnotationIndex

    genes = [
        GeneRecord(
            gene_id="GENE3",
            gene_name="Gamma",
            chrom="chr1",
            start=999,
            end=1500,
            strand="+",
            exons=[ExonRecord(start=1300, end=1350)],
        )
    ]
    peak = PeakRecord(chrom="chr1", start=1310, end=1320, name="peak4")

    result = classify_peak(
        peak=peak,
        index=AnnotationIndex.from_genes(genes),
        promoter_upstream=200,
        promoter_downstream=50,
    )

    assert result.region_class == "Exon"


def test_intronic_peak_outside_promoter_is_classified_as_intron() -> None:
    from app.annotation.classifier import classify_peak
    from app.annotation.index import AnnotationIndex

    genes = [
        GeneRecord(
            gene_id="GENE4",
            gene_name="Delta",
            chrom="chr1",
            start=999,
            end=1500,
            strand="+",
            exons=[ExonRecord(start=1100, end=1150), ExonRecord(start=1300, end=1350)],
        )
    ]
    peak = PeakRecord(chrom="chr1", start=1200, end=1210, name="peak5")

    result = classify_peak(
        peak=peak,
        index=AnnotationIndex.from_genes(genes),
        promoter_upstream=100,
        promoter_downstream=50,
    )

    assert result.region_class == "Intron"
