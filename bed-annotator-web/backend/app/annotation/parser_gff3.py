from __future__ import annotations

from typing import TextIO

from app.annotation.models import ExonRecord, GeneRecord


class Gff3FormatError(ValueError):
    """Raised when a GFF3 file cannot be parsed."""


def parse_gff3(handle: TextIO) -> list[GeneRecord]:
    genes_by_id: dict[str, GeneRecord] = {}
    transcript_to_gene: dict[str, str] = {}

    for line_number, raw_line in enumerate(handle, start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        columns = line.split("\t")
        if len(columns) != 9:
            raise Gff3FormatError(f"Line {line_number} must contain 9 columns")

        chrom, _source, feature_type, start_text, end_text, _score, strand, _phase, attributes_text = columns
        try:
            start_1based = int(start_text)
            end = int(end_text)
        except ValueError as exc:
            raise Gff3FormatError(f"Line {line_number} contains non-integer coordinates") from exc

        _validate_feature_coordinates(line_number=line_number, start_1based=start_1based, end=end)
        start = start_1based - 1
        attributes = _parse_gff3_attributes(attributes_text)

        if feature_type == "gene":
            gene_id = attributes.get("ID")
            if gene_id is None:
                raise Gff3FormatError(f"Line {line_number} is missing ID")
            genes_by_id[gene_id] = GeneRecord(
                gene_id=gene_id,
                gene_name=attributes.get("Name"),
                chrom=chrom,
                start=start,
                end=end,
                strand=strand,
                exons=[],
            )
        elif feature_type in {"mRNA", "transcript"}:
            transcript_id = attributes.get("ID")
            parent_gene_id = attributes.get("Parent")
            if transcript_id and parent_gene_id:
                transcript_to_gene[transcript_id] = parent_gene_id
        elif feature_type == "exon":
            parent_id = attributes.get("Parent")
            if parent_id is None:
                raise Gff3FormatError(f"Line {line_number} is missing Parent")
            gene_id = transcript_to_gene.get(parent_id, parent_id)
            gene = genes_by_id.get(gene_id)
            if gene is None:
                raise Gff3FormatError(f"Line {line_number} references unknown gene {gene_id}")
            gene.exons.append(ExonRecord(start=start, end=end))

    return list(genes_by_id.values())


def _parse_gff3_attributes(raw_attributes: str) -> dict[str, str]:
    attributes: dict[str, str] = {}

    for field in raw_attributes.split(";"):
        item = field.strip()
        if not item:
            continue
        key, _, value = item.partition("=")
        attributes[key] = value

    return attributes


def _validate_feature_coordinates(line_number: int, start_1based: int, end: int) -> None:
    if start_1based < 1 or end < start_1based:
        raise Gff3FormatError(f"Line {line_number} contains invalid coordinates")
