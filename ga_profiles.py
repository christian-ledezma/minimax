from dataclasses import dataclass, replace
from typing import Dict, Optional


@dataclass(frozen=True)
class GAProfile:
    name: str
    population_size: int
    generations: int
    elite_size: int
    tournament_size: int
    mutation_rate: float
    mutation_scale: float
    games_per_opponent: int
    n: int = 4
    altura: int = 2
    seed: int = 42


PROFILES: Dict[str, GAProfile] = {
    "rapido": GAProfile(
        name="rapido",
        population_size=8,
        generations=4,
        elite_size=2,
        tournament_size=3,
        mutation_rate=0.22,
        mutation_scale=0.15,
        games_per_opponent=1,
        n=4,
        altura=2,
        seed=42,
    ),
    "medio": GAProfile(
        name="medio",
        population_size=14,
        generations=10,
        elite_size=3,
        tournament_size=4,
        mutation_rate=0.20,
        mutation_scale=0.13,
        games_per_opponent=2,
        n=4,
        altura=2,
        seed=42,
    ),
    "extenso": GAProfile(
        name="extenso",
        population_size=22,
        generations=18,
        elite_size=4,
        tournament_size=5,
        mutation_rate=0.18,
        mutation_scale=0.10,
        games_per_opponent=3,
        n=4,
        altura=2,
        seed=42,
    ),
}


def get_profile(profile_name: str) -> GAProfile:
    key = (profile_name or "rapido").strip().lower()
    if key not in PROFILES:
        raise ValueError(
            "Perfil desconocido: {}. Opciones: {}".format(
                key, ", ".join(sorted(PROFILES.keys()))
            )
        )
    return PROFILES[key]


def apply_overrides(profile: GAProfile, overrides: Optional[dict] = None) -> GAProfile:
    if not overrides:
        return profile

    valid = {
        "population_size",
        "generations",
        "elite_size",
        "tournament_size",
        "mutation_rate",
        "mutation_scale",
        "games_per_opponent",
        "n",
        "altura",
        "seed",
    }

    clean = {k: v for k, v in overrides.items() if k in valid and v is not None}
    if not clean:
        return profile

    return replace(profile, **clean)
