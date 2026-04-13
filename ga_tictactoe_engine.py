import random
from dataclasses import dataclass
from typing import Dict, List

from ga_profiles import GAProfile
from ga_tictactoe_evaluator import EvaluationMetrics, TicTacToeEvaluator
from ga_weight_space import (
    get_default_weights,
    mutate_weights,
    randomize_around,
    sanitize_weights,
    weight_keys,
)


@dataclass
class ScoredIndividual:
    weights: Dict[str, int]
    metrics: EvaluationMetrics


@dataclass
class TrainingResult:
    best_weights: Dict[str, int]
    best_metrics: EvaluationMetrics
    history: List[Dict[str, float]]


class GATicTacToeEngine:
    def __init__(self, profile: GAProfile, seed: int = None):
        self.profile = profile
        self.seed = profile.seed if seed is None else seed
        self.rng = random.Random(self.seed)
        self.keys = list(weight_keys())

        self.evaluator = TicTacToeEvaluator(
            n=profile.n,
            altura=profile.altura,
            games_per_opponent=profile.games_per_opponent,
        )

        self.base_weights = sanitize_weights(get_default_weights(profile.n))
        self.population = self._init_population()

    def _init_population(self) -> List[Dict[str, int]]:
        pop = [dict(self.base_weights)]
        while len(pop) < self.profile.population_size:
            pop.append(randomize_around(self.base_weights, self.rng, spread=0.30))
        return pop

    def _evaluate_population(self) -> List[ScoredIndividual]:
        scored = []
        for weights in self.population:
            metrics = self.evaluator.evaluate_candidate(weights)
            scored.append(ScoredIndividual(weights=dict(weights), metrics=metrics))

        scored.sort(
            key=lambda s: (
                s.metrics.fitness,
                s.metrics.points,
                s.metrics.wins,
                -s.metrics.avg_time_per_turn,
            ),
            reverse=True,
        )
        return scored

    def _tournament_select(self, scored: List[ScoredIndividual]) -> Dict[str, int]:
        k = min(self.profile.tournament_size, len(scored))
        sampled = self.rng.sample(scored, k)
        sampled.sort(
            key=lambda s: (
                s.metrics.fitness,
                s.metrics.points,
                s.metrics.wins,
                -s.metrics.avg_time_per_turn,
            ),
            reverse=True,
        )
        return dict(sampled[0].weights)

    def _crossover(self, p1: Dict[str, int], p2: Dict[str, int]) -> Dict[str, int]:
        child = {}
        for key in self.keys:
            if self.rng.random() < 0.5:
                child[key] = p1[key]
            else:
                child[key] = p2[key]
        return sanitize_weights(child)

    def _diversity(self, population: List[Dict[str, int]]) -> float:
        if not population:
            return 0.0
        total = 0.0
        for key in self.keys:
            values = [w[key] for w in population]
            mean = sum(values) / len(values)
            var = sum((v - mean) ** 2 for v in values) / len(values)
            total += var ** 0.5
        return total / len(self.keys)

    def _next_population(self, scored: List[ScoredIndividual]) -> List[Dict[str, int]]:
        elite_size = min(self.profile.elite_size, len(scored))
        next_pop = [dict(scored[i].weights) for i in range(elite_size)]

        while len(next_pop) < self.profile.population_size:
            p1 = self._tournament_select(scored)
            p2 = self._tournament_select(scored)
            child = self._crossover(p1, p2)
            child = mutate_weights(
                child,
                rng=self.rng,
                mutation_rate=self.profile.mutation_rate,
                mutation_scale=self.profile.mutation_scale,
            )
            next_pop.append(child)

        return next_pop

    def run(self) -> TrainingResult:
        best_overall = None
        history = []

        for generation in range(1, self.profile.generations + 1):
            scored = self._evaluate_population()
            best = scored[0]

            if (
                best_overall is None
                or best.metrics.fitness > best_overall.metrics.fitness
                or (
                    best.metrics.fitness == best_overall.metrics.fitness
                    and best.metrics.points > best_overall.metrics.points
                )
            ):
                best_overall = best

            avg_fitness = sum(s.metrics.fitness for s in scored) / len(scored)
            history.append(
                {
                    "generation": generation,
                    "best_fitness": best.metrics.fitness,
                    "avg_fitness": avg_fitness,
                    "best_points": best.metrics.points,
                    "best_wins": best.metrics.wins,
                    "best_draws": best.metrics.draws,
                    "best_losses": best.metrics.losses,
                    "diversity": self._diversity([s.weights for s in scored]),
                    "best_weights": dict(best.weights),
                }
            )

            if generation < self.profile.generations:
                self.population = self._next_population(scored)

        return TrainingResult(
            best_weights=dict(best_overall.weights),
            best_metrics=best_overall.metrics,
            history=history,
        )
