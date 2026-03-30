from __future__ import annotations

import io


def test_parse_gtf_collects_gene_and_exon_features() -> None:
    from app.annotation.parser_gtf import parse_gtf

    content = (
        'chr1\tsrc\tgene\t100\t300\t.\t+\t.\tgene_id "GENE1"; gene_name "Alpha";\n'
        'chr1\tsrc\texon\t100\t150\t.\t+\t.\tgene_id "GENE1"; transcript_id "TX1";\n'
        'chr1\tsrc\texon\t200\t250\t.\t+\t.\tgene_id "GENE1"; transcript_id "TX1";\n'
    )

    genes = parse_gtf(io.StringIO(content))

    assert len(genes) == 1
    assert genes[0].gene_id == "GENE1"
    assert genes[0].gene_name == "Alpha"
    assert genes[0].start == 99
    assert genes[0].end == 300
    assert genes[0].exons[0].start == 99
    assert genes[0].exons[0].end == 150
    assert len(genes[0].exons) == 2


def test_parse_gtf_rejects_invalid_coordinates() -> None:
    import pytest

    from app.annotation.parser_gtf import GtfFormatError, parse_gtf

    content = 'chr1\tsrc\tgene\t300\t100\t.\t+\t.\tgene_id "GENE1";\n'

    with pytest.raises(GtfFormatError):
        parse_gtf(io.StringIO(content))


def test_parse_gtf_rejects_non_integer_coordinates() -> None:
    import pytest

    from app.annotation.parser_gtf import GtfFormatError, parse_gtf

    content = 'chr1\tsrc\tgene\tabc\t300\t.\t+\t.\tgene_id "GENE1";\n'

    with pytest.raises(GtfFormatError):
        parse_gtf(io.StringIO(content))


def test_parse_gtf_rejects_missing_gene_id() -> None:
    import pytest

    from app.annotation.parser_gtf import GtfFormatError, parse_gtf

    content = 'chr1\tsrc\tgene\t100\t300\t.\t+\t.\tgene_name "Alpha";\n'

    with pytest.raises(GtfFormatError):
        parse_gtf(io.StringIO(content))
