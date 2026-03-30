from __future__ import annotations

from typing import TextIO

from app.annotation.models import PeakRecord


class BedFormatError(ValueError):
    """Raised when a BED file does not match the supported format."""


def parse_bed(handle: TextIO) -> list[PeakRecord]:
    peaks: list[PeakRecord] = []

    for line_number, raw_line in enumerate(handle, start=1):
        line = raw_line.strip()
        if not line or line.startswith("#") or line.startswith("track ") or line.startswith("browser "):
            continue

        columns = line.split("\t")
        if len(columns) < 3:
            raise BedFormatError(f"Line {line_number} must contain at least 3 columns")

        chrom = columns[0]
        try:
            start = int(columns[1])
            end = int(columns[2])
        except ValueError as exc:
            raise BedFormatError(f"Line {line_number} contains non-integer coordinates") from exc

        if start < 0 or end <= start:
            raise BedFormatError(f"Line {line_number} contains invalid coordinates")

        name = columns[3] if len(columns) >= 4 and columns[3] else None
        peaks.append(PeakRecord(chrom=chrom, start=start, end=end, name=name))

    return peaks
