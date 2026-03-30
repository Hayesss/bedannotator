from __future__ import annotations

from dataclasses import dataclass

from app.annotation.models import GeneRecord


@dataclass(slots=True)
class AnnotationIndex:
    genes_by_chrom: dict[str, list[GeneRecord]]

    @classmethod
    def from_genes(cls, genes: list[GeneRecord]) -> "AnnotationIndex":
        genes_by_chrom: dict[str, list[GeneRecord]] = {}
        for gene in genes:
            genes_by_chrom.setdefault(gene.chrom, []).append(gene)

        for chrom_genes in genes_by_chrom.values():
            chrom_genes.sort(key=lambda gene: gene.start)

        return cls(genes_by_chrom=genes_by_chrom)

    def genes_for_chrom(self, chrom: str) -> list[GeneRecord]:
        return self.genes_by_chrom.get(chrom, [])
