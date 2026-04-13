import json
import os
from datetime import datetime, timezone
from typing import Dict, Optional

from ga_weight_space import sanitize_weights, weight_keys


SCHEMA_VERSION = "agente_tres_en_raya_weights_v1"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _validate_weights(weights: Dict[str, float]) -> Dict[str, int]:
    clean = sanitize_weights(weights)
    missing = [k for k in weight_keys() if k not in clean]
    if missing:
        raise ValueError("Faltan claves de pesos: {}".format(missing))
    return clean


def save_weights(file_path: str, weights: Dict[str, float], meta: Optional[dict] = None) -> str:
    payload = {
        "schema": SCHEMA_VERSION,
        "created_at": _utc_now_iso(),
        "weights": _validate_weights(weights),
        "meta": meta or {},
    }
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, sort_keys=True)
    return file_path


def load_weights(file_path: str) -> Dict[str, int]:
    with open(file_path, "r", encoding="utf-8") as f:
        payload = json.load(f)

    schema = payload.get("schema")
    if schema != SCHEMA_VERSION:
        raise ValueError(
            "Schema incompatible: {}. Esperado: {}".format(schema, SCHEMA_VERSION)
        )

    weights = payload.get("weights")
    if not isinstance(weights, dict):
        raise ValueError("Archivo invalido: campo 'weights' ausente o mal formado")

    return _validate_weights(weights)


def save_generation_snapshot(
    weights_dir: str,
    generation: int,
    weights: Dict[str, float],
    fitness: float,
    extra_meta: Optional[dict] = None,
) -> str:
    file_name = "gen_{:03d}.json".format(generation)
    file_path = os.path.join(weights_dir, file_name)
    meta = {"generation": generation, "fitness": fitness}
    if extra_meta:
        meta.update(extra_meta)
    save_weights(file_path, weights, meta=meta)
    return file_path
