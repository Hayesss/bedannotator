from __future__ import annotations

import io


def test_parse_gff3_collects_gene_and_exon_features() -> None:
    from app.annotation.parser_gff3 import parse_gff3

    content = (
        "##gff-version 3\n"
        "chr1\tsrc\tgene\t100\t300\t.\t+\t.\tID=gene:GENE1;Name=Alpha\n"
        "chr1\tsrc\tmRNA\t100\t300\t.\t+\t.\tID=tx:TX1;Parent=gene:GENE1\n"
        "chr1\tsrc\texon\t100\t150\t.\t+\t.\tID=exon:1;Parent=tx:TX1\n"
        "chr1\tsrc\texon\t200\t250\t.\t+\t.\tID=exon:2;Parent=tx:TX1\n"
    )

    genes = parse_gff3(io.StringIO(content))

    assert len(genes) == 1
    assert genes[0].gene_id == "gene:GENE1"
    assert genes[0].gene_name == "Alpha"
    assert genes[0].start == 99
    assert genes[0].end == 300
    assert genes[0].exons[0].start == 99
    assert genes[0].exons[0].end == 150
    assert len(genes[0].exons) == 2


def test_parse_gff3_rejects_invalid_coordinates() -> None:
    import pytest

    from app.annotation.parser_gff3 import Gff3FormatError, parse_gff3

    content = "chr1\tsrc\tgene\t300\t100\t.\t+\t.\tID=gene:GENE1;Name=Alpha\n"

    with pytest.raises(Gff3FormatError):
        parse_gff3(io.StringIO(content))


def test_parse_gff3_rejects_non_integer_coordinates() -> None:
    import pytest

    from app.annotation.parser_gff3 import Gff3FormatError, parse_gff3

    content = "chr1\tsrc\tgene\tabc\t300\t.\t+\t.\tID=gene:GENE1;Name=Alpha\n"

    with pytest.raises(Gff3FormatError):
        parse_gff3(io.StringIO(content))


def test_parse_gff3_rejects_missing_gene_id() -> None:
    import pytest

    from app.annotation.parser_gff3 import Gff3FormatError, parse_gff3

    content = "chr1\tsrc\tgene\t100\t300\t.\t+\t.\tName=Alpha\n"

    with pytest.raises(Gff3FormatError):
        parse_gff3(io.StringIO(content))


def test_parse_gff3_rejects_missing_parent() -> None:
    import pytest

    from app.annotation.parser_gff3 import Gff3FormatError, parse_gff3

    content = "chr1\tsrc\texon\t100\t150\t.\t+\t.\tID=exon:1\n"

    with pytest.raises(Gff3FormatError):
        parse_gff3(io.StringIO(content))


def test_parse_gff3_rejects_unknown_parent_reference() -> None:
    import pytest

    from app.annotation.parser_gff3 import Gff3FormatError, parse_gff3

    content = (
        "##gff-version 3\n"
        "chr1\tsrc\texon\t100\t150\t.\t+\t.\tID=exon:1;Parent=tx:UNKNOWN\n"
    )

    with pytest.raises(Gff3FormatError):
        parse_gff3(io.StringIO(content))
