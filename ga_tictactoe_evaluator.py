from dataclasses import dataclass
from itertools import combinations
from typing import Dict, Iterable, List, Optional

from AgenteTresEnRaya import AgenteTresEnRaya
from Tablero import Tablero
from ga_weight_space import sanitize_weights


@dataclass
class EvaluationMetrics:
    fitness: float
    games: int
    wins: int
    draws: int
    losses: int
    points: int
    win_rate: float
    avg_time_per_turn: float
    avg_nodos_por_turno: float


class TicTacToeEvaluator:
    def __init__(
        self,
        n: int = 4,
        altura: int = 2,
        games_per_opponent: int = 1,
        opponent_presets: Iterable[str] = ("balanceado", "defensivo", "agresivo"),
    ):
        self.n = n
        self.altura = altura
        self.games_per_opponent = games_per_opponent
        self.opponent_presets = tuple(opponent_presets)

    def _build_agent(
        self,
        label: str,
        preset: Optional[str] = None,
        weights: Optional[Dict[str, float]] = None,
    ) -> AgenteTresEnRaya:
        agent = AgenteTresEnRaya(self.n)
        agent.tecnica = "fun_eval"
        agent.altura = self.altura
        agent.imprimir_tiempo = False
        agent.etiqueta = label
        agent.preset = preset or "personalizado"

        if preset:
            agent.usar_preset_pesos(preset)
        if weights:
            agent.pesos_eval.update(sanitize_weights(weights))

        return agent

    def _play_game(
        self,
        x_label: str,
        o_label: str,
        x_preset: Optional[str] = None,
        o_preset: Optional[str] = None,
        x_weights: Optional[Dict[str, float]] = None,
        o_weights: Optional[Dict[str, float]] = None,
    ) -> Dict[str, object]:
        tablero = Tablero(self.n, verbose=False)
        ia_x = self._build_agent(x_label, preset=x_preset, weights=x_weights)
        ia_o = self._build_agent(o_label, preset=o_preset, weights=o_weights)

        tablero.insertar(ia_x)
        tablero.insertar(ia_o)
        tablero.run()

        utilidad = tablero.juegoActual.get_utilidad
        if utilidad > 0:
            winner = x_label
        elif utilidad < 0:
            winner = o_label
        else:
            winner = "Empate"

        resumen = {
            fila["etiqueta"]: fila
            for fila in tablero.obtener_resumen_metricas()
            if "etiqueta" in fila
        }
        return {"winner": winner, "resumen": resumen}

    def evaluate_candidate(self, weights: Dict[str, float]) -> EvaluationMetrics:
        candidate_label = "ga_candidate"
        wins = 0
        draws = 0
        losses = 0
        points = 0
        total_turns = 0
        total_time = 0.0
        total_npt = 0.0

        for preset in self.opponent_presets:
            for _ in range(self.games_per_opponent):
                res_x = self._play_game(
                    x_label=candidate_label,
                    o_label="preset_{}".format(preset),
                    x_weights=weights,
                    o_preset=preset,
                )
                res_o = self._play_game(
                    x_label="preset_{}".format(preset),
                    o_label=candidate_label,
                    x_preset=preset,
                    o_weights=weights,
                )

                for result in (res_x, res_o):
                    winner = result["winner"]
                    if winner == candidate_label:
                        wins += 1
                        points += 3
                    elif winner == "Empate":
                        draws += 1
                        points += 1
                    else:
                        losses += 1

                    fila = result["resumen"].get(candidate_label, {})
                    total_turns += fila.get("turnos", 0)
                    total_time += fila.get("tiempo_seg", 0.0)
                    total_npt += fila.get("nodos_por_turno", 0.0)

        games = wins + draws + losses
        win_rate = (wins / games) if games else 0.0
        avg_time = (total_time / total_turns) if total_turns else 0.0
        avg_npt = (total_npt / games) if games else 0.0

        # Fitness prioriza resultados; eficiencia solo desempata suavemente.
        score_per_game = (points / games) if games else 0.0
        efficiency_penalty = (avg_time * 0.05) + (avg_npt / 200000.0)
        fitness = score_per_game + (0.25 * win_rate) - efficiency_penalty

        return EvaluationMetrics(
            fitness=fitness,
            games=games,
            wins=wins,
            draws=draws,
            losses=losses,
            points=points,
            win_rate=win_rate,
            avg_time_per_turn=avg_time,
            avg_nodos_por_turno=avg_npt,
        )

    def run_round_robin(
        self,
        participants: List[Dict[str, object]],
        games_per_pair: int = 1,
    ) -> Dict[str, Dict[str, float]]:
        stats = {}
        for p in participants:
            stats[p["name"]] = {
                "agent": p["name"],
                "games": 0,
                "wins": 0,
                "draws": 0,
                "losses": 0,
                "points": 0,
                "total_turns": 0,
                "total_time": 0.0,
                "sum_nodos_por_turno": 0.0,
            }

        for p1, p2 in combinations(participants, 2):
            for _ in range(games_per_pair):
                # Ida: p1 como X
                result_1 = self._play_game(
                    x_label=p1["name"],
                    o_label=p2["name"],
                    x_preset=p1.get("preset"),
                    o_preset=p2.get("preset"),
                    x_weights=p1.get("weights"),
                    o_weights=p2.get("weights"),
                )
                self._apply_result(stats, p1["name"], p2["name"], result_1)

                # Vuelta: p2 como X
                result_2 = self._play_game(
                    x_label=p2["name"],
                    o_label=p1["name"],
                    x_preset=p2.get("preset"),
                    o_preset=p1.get("preset"),
                    x_weights=p2.get("weights"),
                    o_weights=p1.get("weights"),
                )
                self._apply_result(stats, p2["name"], p1["name"], result_2)

        for agent_name, row in stats.items():
            games = row["games"]
            turns = row["total_turns"]
            row["win_rate"] = (row["wins"] / games) if games else 0.0
            row["avg_points"] = (row["points"] / games) if games else 0.0
            row["avg_time_per_turn"] = (row["total_time"] / turns) if turns else 0.0
            row["avg_nodos_por_turno"] = (
                row["sum_nodos_por_turno"] / games if games else 0.0
            )
            del row["total_turns"]
            del row["total_time"]
            del row["sum_nodos_por_turno"]

        return stats

    def _apply_result(self, stats, x_name, o_name, result):
        winner = result["winner"]
        resumen = result.get("resumen", {})

        for name in (x_name, o_name):
            row = stats[name]
            row["games"] += 1
            fila = resumen.get(name, {})
            row["total_turns"] += fila.get("turnos", 0)
            row["total_time"] += fila.get("tiempo_seg", 0.0)
            row["sum_nodos_por_turno"] += fila.get("nodos_por_turno", 0.0)

        if winner == "Empate":
            stats[x_name]["draws"] += 1
            stats[o_name]["draws"] += 1
            stats[x_name]["points"] += 1
            stats[o_name]["points"] += 1
            return

        if winner == x_name:
            winner_name, loser_name = x_name, o_name
        else:
            winner_name, loser_name = o_name, x_name

        stats[winner_name]["wins"] += 1
        stats[winner_name]["points"] += 3
        stats[loser_name]["losses"] += 1
