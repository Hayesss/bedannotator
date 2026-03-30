from __future__ import annotations

from app.annotation.index import AnnotationIndex
from app.annotation.models import GeneRecord, PeakAnnotation, PeakRecord


REGION_PRIORITY = ("Promoter", "Exon", "Intron", "Intergenic")


def classify_peak(
    peak: PeakRecord,
    index: AnnotationIndex,
    promoter_upstream: int,
    promoter_downstream: int,
) -> PeakAnnotation:
    chrom_genes = index.genes_for_chrom(peak.chrom)
    overlapping_genes = [gene for gene in chrom_genes if _intervals_overlap(peak.start, peak.end, gene.start, gene.end)]
    nearest_gene, distance_to_tss = _nearest_gene(peak=peak, genes=chrom_genes)

    matched_classes: set[str] = set()
    for gene in chrom_genes:
        if _peak_hits_promoter(
            peak=peak,
            gene=gene,
            promoter_upstream=promoter_upstream,
            promoter_downstream=promoter_downstream,
        ):
            matched_classes.add("Promoter")
        if _peak_hits_exon(peak=peak, gene=gene):
            matched_classes.add("Exon")
        if _intervals_overlap(peak.start, peak.end, gene.start, gene.end):
            matched_classes.add("Intron")

    region_class = next((name for name in REGION_PRIORITY if name in matched_classes), "Intergenic")
    if region_class == "Intron" and "Exon" in matched_classes:
        region_class = "Exon"

    return PeakAnnotation(
        chrom=peak.chrom,
        start=peak.start,
        end=peak.end,
        peak_name=peak.name,
        region_class=region_class,
        nearest_gene_id=nearest_gene.gene_id if nearest_gene else None,
        nearest_gene_name=nearest_gene.gene_name if nearest_gene else None,
        nearest_gene_strand=nearest_gene.strand if nearest_gene else None,
        distance_to_tss=distance_to_tss,
        overlapping_gene_count=len(overlapping_genes),
    )


def _nearest_gene(peak: PeakRecord, genes: list[GeneRecord]) -> tuple[GeneRecord | None, int | None]:
    if not genes:
        return None, None

    best_gene = min(genes, key=lambda gene: _distance_from_peak_to_tss(peak, _tss(gene)))
    return best_gene, _distance_from_peak_to_tss(peak, _tss(best_gene))


def _peak_hits_promoter(peak: PeakRecord, gene: GeneRecord, promoter_upstream: int, promoter_downstream: int) -> bool:
    tss = _tss(gene)
    if gene.strand == "+":
        promoter_start = tss - promoter_upstream
        promoter_end = tss + promoter_downstream + 1
    else:
        promoter_start = tss - promoter_downstream
        promoter_end = tss + promoter_upstream + 1

    return _intervals_overlap(peak.start, peak.end, promoter_start, promoter_end)


def _peak_hits_exon(peak: PeakRecord, gene: GeneRecord) -> bool:
    return any(_intervals_overlap(peak.start, peak.end, exon.start, exon.end) for exon in gene.exons)


def _tss(gene: GeneRecord) -> int:
    return gene.start if gene.strand == "+" else gene.end - 1


def _intervals_overlap(start_a: int, end_a: int, start_b: int, end_b: int) -> bool:
    return start_a < end_b and start_b < end_a


def _distance_from_peak_to_tss(peak: PeakRecord, tss: int) -> int:
    if peak.start <= tss < peak.end:
        return 0
    if tss < peak.start:
        return peak.start - tss
    return tss - (peak.end - 1)
