from __future__ import annotations

import io

import pytest


def test_parse_bed_accepts_three_and_four_column_rows() -> None:
    from app.annotation.parser_bed import parse_bed

    content = "chr1\t10\t20\tpeak1\nchr1\t30\t50\n"

    peaks = parse_bed(io.StringIO(content))

    assert len(peaks) == 2
    assert peaks[0].chrom == "chr1"
    assert peaks[0].start == 10
    assert peaks[0].end == 20
    assert peaks[0].name == "peak1"
    assert peaks[1].name is None


def test_parse_bed_skips_track_and_browser_lines() -> None:
    from app.annotation.parser_bed import parse_bed

    content = (
        "track name=example description=test\n"
        "browser position chr1:1-1000\n"
        "chr1\t10\t20\tpeak1\n"
    )

    peaks = parse_bed(io.StringIO(content))

    assert len(peaks) == 1
    assert peaks[0].name == "peak1"


def test_parse_bed_rejects_rows_with_fewer_than_three_columns() -> None:
    from app.annotation.parser_bed import BedFormatError, parse_bed

    with pytest.raises(BedFormatError):
        parse_bed(io.StringIO("chr1\t10\n"))


def test_parse_bed_rejects_invalid_coordinates() -> None:
    from app.annotation.parser_bed import BedFormatError, parse_bed

    with pytest.raises(BedFormatError):
        parse_bed(io.StringIO("chr1\t20\t10\n"))
