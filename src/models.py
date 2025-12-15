from dataclasses import dataclass
from typing import List, Optional, Dict, Any, Literal

AlgorithmName = Literal["FIFO", "LRU", "OPT"]

@dataclass
class Step:
    i: int                          # índice del paso
    page: int                       # página referenciada
    hit: bool                       # True si ya estaba
    fault: bool                     # True si hubo fallo de página
    frames_before: List[Optional[int]]
    frames_after: List[Optional[int]]
    victim: Optional[int] = None    # página reemplazada (si hubo)
    victim_index: Optional[int] = None  # índice de marco reemplazado
    note: Optional[str] = None      # explicación corta

    def to_dict(self) -> Dict[str, Any]:
        return {
            "i": self.i,
            "page": self.page,
            "hit": self.hit,
            "fault": self.fault,
            "frames_before": self.frames_before,
            "frames_after": self.frames_after,
            "victim": self.victim,
            "victim_index": self.victim_index,
            "note": self.note,
        }

@dataclass
class SimulationResult:
    algorithm: str
    frames_count: int
    reference_string: List[int]
    faults: int
    hits: int
    fault_rate: float
    hit_rate: float
    steps: List[Step]

    def to_dict(self) -> Dict[str, Any]:
        return {
            "algorithm": self.algorithm,
            "frames_count": self.frames_count,
            "reference_string": self.reference_string,
            "faults": self.faults,
            "hits": self.hits,
            "fault_rate": self.fault_rate,
            "hit_rate": self.hit_rate,
            "steps": [s.to_dict() for s in self.steps],
        }
