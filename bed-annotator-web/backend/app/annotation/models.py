from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class PeakRecord:
    chrom: str
    start: int
    end: int
    name: str | None = None


@dataclass(slots=True)
class ExonRecord:
    start: int
    end: int


@dataclass(slots=True)
class GeneRecord:
    gene_id: str
    gene_name: str | None
    chrom: str
    start: int
    end: int
    strand: str
    exons: list[ExonRecord]


@dataclass(slots=True)
class PeakAnnotation:
    chrom: str
    start: int
    end: int
    peak_name: str | None
    region_class: str
    nearest_gene_id: str | None
    nearest_gene_name: str | None
    nearest_gene_strand: str | None
    distance_to_tss: int | None
    overlapping_gene_count: int
