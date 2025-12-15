from typing import List, Optional, Dict
from .models import Step, SimulationResult, AlgorithmName
from .utils import clone_frames

def simulate(reference_string: List[int], frames_count: int, algorithm: AlgorithmName) -> SimulationResult:
    if algorithm == "FIFO":
        steps = _fifo(reference_string, frames_count)
    elif algorithm == "LRU":
        steps = _lru(reference_string, frames_count)
    elif algorithm == "OPT":
        steps = _opt(reference_string, frames_count)
    else:
        raise ValueError("Algoritmo no soportado")

    faults = sum(1 for s in steps if s.fault)
    hits = len(steps) - faults

    fault_rate = faults / len(steps) if steps else 0.0
    hit_rate = hits / len(steps) if steps else 0.0

    return SimulationResult(
        algorithm=algorithm,
        frames_count=frames_count,
        reference_string=reference_string,
        faults=faults,
        hits=hits,
        fault_rate=round(fault_rate, 4),
        hit_rate=round(hit_rate, 4),
        steps=steps,
    )

def _fifo(ref: List[int], k: int) -> List[Step]:
    frames: List[Optional[int]] = [None] * k
    queue: List[int] = []  # guarda índices de frame en orden de llegada

    steps: List[Step] = []

    for i, page in enumerate(ref):
        before = clone_frames(frames)

        if page in frames:
            steps.append(Step(
                i=i, page=page, hit=True, fault=False,
                frames_before=before, frames_after=clone_frames(frames),
                note="HIT: la página ya estaba en memoria (FIFO no cambia orden)."
            ))
            continue

        # fallo
        if None in frames:
            empty_idx = frames.index(None)
            frames[empty_idx] = page
            queue.append(empty_idx)
            steps.append(Step(
                i=i, page=page, hit=False, fault=True,
                frames_before=before, frames_after=clone_frames(frames),
                victim=None, victim_index=None,
                note=f"FAULT: se cargó en marco vacío {empty_idx}."
            ))
        else:
            victim_frame_idx = queue.pop(0)
            victim_page = frames[victim_frame_idx]
            frames[victim_frame_idx] = page
            queue.append(victim_frame_idx)
            steps.append(Step(
                i=i, page=page, hit=False, fault=True,
                frames_before=before, frames_after=clone_frames(frames),
                victim=victim_page, victim_index=victim_frame_idx,
                note=f"FAULT: memoria llena, FIFO reemplaza la más antigua (marco {victim_frame_idx})."
            ))

    return steps

def _lru(ref: List[int], k: int) -> List[Step]:
    frames: List[Optional[int]] = [None] * k
    last_used: Dict[int, int] = {}  # page -> last index i
    steps: List[Step] = []

    for i, page in enumerate(ref):
        before = clone_frames(frames)

        if page in frames:
            last_used[page] = i
            steps.append(Step(
                i=i, page=page, hit=True, fault=False,
                frames_before=before, frames_after=clone_frames(frames),
                note="HIT: se actualiza el último uso (LRU)."
            ))
            continue

        # fallo
        if None in frames:
            empty_idx = frames.index(None)
            frames[empty_idx] = page
            last_used[page] = i
            steps.append(Step(
                i=i, page=page, hit=False, fault=True,
                frames_before=before, frames_after=clone_frames(frames),
                note=f"FAULT: se cargó en marco vacío {empty_idx}."
            ))
        else:
            # elegir víctima: la página con menor last_used (menos recientemente usada)
            victim_page = min((p for p in frames if p is not None), key=lambda p: last_used.get(p, -1))
            victim_idx = frames.index(victim_page)
            frames[victim_idx] = page
            # actualizar usos
            last_used[page] = i
            # opcional: borrar víctima del dict (no es obligatorio, pero limpio)
            if victim_page in last_used:
                del last_used[victim_page]
            steps.append(Step(
                i=i, page=page, hit=False, fault=True,
                frames_before=before, frames_after=clone_frames(frames),
                victim=victim_page, victim_index=victim_idx,
                note=f"FAULT: LRU reemplaza la menos usada recientemente (página {victim_page} en marco {victim_idx})."
            ))

    return steps

def _opt(ref: List[int], k: int) -> List[Step]:
    frames: List[Optional[int]] = [None] * k
    steps: List[Step] = []

    for i, page in enumerate(ref):
        before = clone_frames(frames)

        if page in frames:
            steps.append(Step(
                i=i, page=page, hit=True, fault=False,
                frames_before=before, frames_after=clone_frames(frames),
                note="HIT: la página ya estaba en memoria (Óptimo no reemplaza)."
            ))
            continue

        # fallo
        if None in frames:
            empty_idx = frames.index(None)
            frames[empty_idx] = page
            steps.append(Step(
                i=i, page=page, hit=False, fault=True,
                frames_before=before, frames_after=clone_frames(frames),
                note=f"FAULT: se cargó en marco vacío {empty_idx}."
            ))
        else:
            # elegir víctima: la que se usará más tarde en el futuro (o nunca)
            future = ref[i+1:]

            def next_use_distance(p: int) -> int:
                if p not in future:
                    return 10**9  # nunca se usa -> ideal para reemplazar
                return future.index(p)  # distancia relativa

            # página con mayor distancia
            victim_page = max((p for p in frames if p is not None), key=next_use_distance)
            victim_idx = frames.index(victim_page)
            frames[victim_idx] = page
            steps.append(Step(
                i=i, page=page, hit=False, fault=True,
                frames_before=before, frames_after=clone_frames(frames),
                victim=victim_page, victim_index=victim_idx,
                note=f"FAULT: Óptimo reemplaza la que se usará más tarde (o nunca): {victim_page} en marco {victim_idx}."
            ))

    return steps
def compare_algorithms(reference_string: List[int], frames_count: int, include_steps: bool = False):
    algorithms = ["FIFO", "LRU", "OPT"]
    results = []

    for algo in algorithms:
        result = simulate(reference_string, frames_count, algo)

        entry = {
            "algorithm": algo,
            "faults": result.faults,
            "hits": result.hits,
            "fault_rate": result.fault_rate,
            "hit_rate": result.hit_rate,
        }

        if include_steps:
            entry["steps"] = [s.to_dict() for s in result.steps]

        results.append(entry)

    # elegir el mejor (menor número de fallos)
    best = min(results, key=lambda x: x["faults"])["algorithm"]

    return {
        "reference_string": reference_string,
        "frames": frames_count,
        "results": results,
        "best_algorithm": best
    }
