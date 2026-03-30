from __future__ import annotations

from typing import TextIO

from app.annotation.models import ExonRecord, GeneRecord


class GtfFormatError(ValueError):
    """Raised when a GTF file cannot be parsed."""


def parse_gtf(handle: TextIO) -> list[GeneRecord]:
    genes_by_id: dict[str, GeneRecord] = {}

    for line_number, raw_line in enumerate(handle, start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        columns = line.split("\t")
        if len(columns) != 9:
            raise GtfFormatError(f"Line {line_number} must contain 9 columns")

        chrom, _source, feature_type, start_text, end_text, _score, strand, _phase, attributes_text = columns
        try:
            start_1based = int(start_text)
            end = int(end_text)
        except ValueError as exc:
            raise GtfFormatError(f"Line {line_number} contains non-integer coordinates") from exc

        _validate_feature_coordinates(line_number=line_number, start_1based=start_1based, end=end)
        start = start_1based - 1
        attributes = _parse_gtf_attributes(attributes_text)
        gene_id = attributes.get("gene_id")
        if gene_id is None:
            raise GtfFormatError(f"Line {line_number} is missing gene_id")

        if feature_type == "gene":
            genes_by_id[gene_id] = GeneRecord(
                gene_id=gene_id,
                gene_name=attributes.get("gene_name"),
                chrom=chrom,
                start=start,
                end=end,
                strand=strand,
                exons=[],
            )
        elif feature_type == "exon":
            gene = genes_by_id.setdefault(
                gene_id,
                GeneRecord(
                    gene_id=gene_id,
                    gene_name=attributes.get("gene_name"),
                    chrom=chrom,
                    start=start,
                    end=end,
                    strand=strand,
                    exons=[],
                ),
            )
            gene.start = min(gene.start, start)
            gene.end = max(gene.end, end)
            gene.exons.append(ExonRecord(start=start, end=end))

    return list(genes_by_id.values())


def _parse_gtf_attributes(raw_attributes: str) -> dict[str, str]:
    attributes: dict[str, str] = {}

    for field in raw_attributes.split(";"):
        item = field.strip()
        if not item:
            continue
        key, _, value = item.partition(" ")
        attributes[key] = value.strip().strip('"')

    return attributes


def _validate_feature_coordinates(line_number: int, start_1based: int, end: int) -> None:
    if start_1based < 1 or end < start_1based:
        raise GtfFormatError(f"Line {line_number} contains invalid coordinates")
