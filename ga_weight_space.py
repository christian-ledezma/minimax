import random
from typing import Dict, Iterable, Tuple

from AgenteTresEnRaya import AgenteTresEnRaya


WeightSpec = Tuple[float, float, type]


WEIGHT_SPECS: Dict[str, WeightSpec] = {
    "terminal_gana": (50000, 250000, int),
    "terminal_pierde": (-250000, -50000, int),
    "linea_factor": (1, 12, int),
    "linea_enemiga_factor": (1, 12, int),
    "linea_exponente": (2, 4, int),
    "linea_vacia_bonus": (0, 8, int),
    "linea_vacia_penal": (0, 8, int),
    "amenaza_propia": (20, 250, int),
    "amenaza_rival": (20, 250, int),
    "doble_amenaza_propia": (5, 120, int),
    "doble_amenaza_rival": (5, 120, int),
    "centro": (0, 25, int),
    "esquina": (0, 15, int),
    "iniciativa": (0, 12, int),
}


def weight_keys() -> Iterable[str]:
    return WEIGHT_SPECS.keys()


def get_default_weights(n: int = 4) -> Dict[str, int]:
    agente = AgenteTresEnRaya(n)
    return dict(agente.pesos_eval)


def _coerce(key: str, value: float):
    lower, upper, caster = WEIGHT_SPECS[key]
    v = min(max(value, lower), upper)
    if caster is int:
        return int(round(v))
    return float(v)


def sanitize_weights(weights: Dict[str, float], base: Dict[str, float] = None) -> Dict[str, int]:
    if base is None:
        base = get_default_weights()

    merged = dict(base)
    merged.update(weights or {})

    clean = {}
    for key in WEIGHT_SPECS:
        clean[key] = _coerce(key, merged[key])
    return clean


def randomize_around(
    weights: Dict[str, float],
    rng: random.Random,
    spread: float = 0.25,
) -> Dict[str, int]:
    candidate = {}
    for key, (lower, upper, _) in WEIGHT_SPECS.items():
        width = upper - lower
        delta = rng.uniform(-spread, spread) * width
        candidate[key] = _coerce(key, weights[key] + delta)
    return candidate


def mutate_weights(
    weights: Dict[str, float],
    rng: random.Random,
    mutation_rate: float,
    mutation_scale: float,
) -> Dict[str, int]:
    mutated = dict(weights)
    for key, (lower, upper, _) in WEIGHT_SPECS.items():
        if rng.random() > mutation_rate:
            continue
        width = upper - lower
        delta = rng.gauss(0.0, max(0.0001, mutation_scale) * width)
        mutated[key] = _coerce(key, mutated[key] + delta)

    return sanitize_weights(mutated, base=weights)
