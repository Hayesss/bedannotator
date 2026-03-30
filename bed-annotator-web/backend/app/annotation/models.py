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
