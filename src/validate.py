from typing import Any, Dict, List, Tuple
from .models import AlgorithmName

ALLOWED_ALGOS = {"FIFO", "LRU", "OPT"}

class ValidationError(Exception):
    pass

def _parse_reference_string(value: Any) -> List[int]:
    """
    Acepta:
    - lista de enteros: [7,0,1,2]
    - string: "7,0,1,2" o "7 0 1 2"
    """
    if isinstance(value, list):
        if not value:
            raise ValidationError("La secuencia de páginas no puede estar vacía.")
        out = []
        for x in value:
            if not isinstance(x, int):
                raise ValidationError("La secuencia debe contener solo enteros.")
            if x < 0:
                raise ValidationError("No se permiten páginas negativas.")
            out.append(x)
        return out

    if isinstance(value, str):
        raw = value.strip()
        if not raw:
            raise ValidationError("La secuencia de páginas no puede estar vacía.")
        # soporta coma o espacios
        parts = [p.strip() for p in raw.replace(" ", ",").split(",") if p.strip() != ""]
        if not parts:
            raise ValidationError("La secuencia de páginas no puede estar vacía.")
        out = []
        for p in parts:
            if not p.isdigit():
                raise ValidationError(f"Valor inválido en secuencia: '{p}'. Deben ser enteros >= 0.")
            out.append(int(p))
        return out

    raise ValidationError("Formato inválido para la secuencia. Usa lista de enteros o string '7,0,1,2'.")

def validate_payload(payload: Dict[str, Any]) -> Tuple[List[int], int, AlgorithmName]:
    if not isinstance(payload, dict):
        raise ValidationError("El body debe ser un JSON objeto.")

    if "reference_string" not in payload:
        raise ValidationError("Falta 'reference_string'.")
    if "frames" not in payload:
        raise ValidationError("Falta 'frames'.")
    if "algorithm" not in payload:
        raise ValidationError("Falta 'algorithm' (FIFO | LRU | OPT).")

    reference_string = _parse_reference_string(payload["reference_string"])

    frames = payload["frames"]
    if not isinstance(frames, int):
        raise ValidationError("'frames' debe ser un entero.")
    if frames <= 0:
        raise ValidationError("'frames' debe ser > 0.")
    if frames > 20:
        # límite didáctico (para UI/tabla)
        raise ValidationError("'frames' demasiado grande (máximo recomendado 20).")

    algo = payload["algorithm"]
    if not isinstance(algo, str):
        raise ValidationError("'algorithm' debe ser string.")
    algo = algo.strip().upper()
    if algo not in ALLOWED_ALGOS:
        raise ValidationError("Algoritmo inválido. Usa: FIFO, LRU, OPT.")

    return reference_string, frames, algo  # type: ignore

def validate_compare_payload(payload: Dict[str, Any]):
    reference_string, frames, _ = validate_payload({
        "reference_string": payload.get("reference_string"),
        "frames": payload.get("frames"),
        "algorithm": "FIFO"  # dummy, solo para reutilizar validación
    })

    include_steps = payload.get("include_steps", False)
    if not isinstance(include_steps, bool):
        raise ValidationError("'include_steps' debe ser booleano (true / false).")

    return reference_string, frames, include_steps
