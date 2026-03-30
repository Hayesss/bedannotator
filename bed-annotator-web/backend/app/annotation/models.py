from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class PeakRecord:
    chrom: str
    start: int
    end: int
    name: str | None = None
