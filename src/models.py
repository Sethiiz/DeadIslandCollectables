from __future__ import annotations
from dataclasses import dataclass


@dataclass
class AreaResult:
    name: str
    total: int
    collected: list[int]
    missing: list[int]

    @property
    def complete(self) -> bool:
        return not self.missing


@dataclass
class CollectableReport:
    collected: list[int]
    missing: list[int]
    areas: list[AreaResult]

    @property
    def total(self) -> int:
        return 100

    @property
    def collected_count(self) -> int:
        return len(self.collected)

    @property
    def missing_count(self) -> int:
        return len(self.missing)
