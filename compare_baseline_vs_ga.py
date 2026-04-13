import argparse
import csv
import json
import os
from datetime import datetime

from ga_profiles import apply_overrides, get_profile
from ga_tictactoe_evaluator import TicTacToeEvaluator
from ga_weights_store import load_weights


def _parse_args():
    parser = argparse.ArgumentParser(description="Compara baseline vs mejor GA")
    parser.add_argument("--profile", default="rapido", choices=["rapido", "medio", "extenso"])
    parser.add_argument("--games-per-pair", type=int, default=None)
    parser.add_argument("--n", type=int, default=None)
    parser.add_argument("--altura", type=int, default=None)
    parser.add_argument(
        "--weights-file",
        default=os.path.join(os.path.dirname(__file__), "ga_outputs", "weights", "best_latest.json"),
    )
    parser.add_argument("--output-dir", default=os.path.join(os.path.dirname(__file__), "ga_outputs"))
    return parser.parse_args()


def _write_table(path, rows):
    fields = [
        "agent",
        "games",
        "wins",
        "draws",
        "losses",
        "points",
        "avg_points",
        "win_rate",
        "avg_time_per_turn",
        "avg_nodos_por_turno",
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def main():
    args = _parse_args()
    profile = get_profile(args.profile)
    profile = apply_overrides(
        profile,
        {
            "n": args.n,
            "altura": args.altura,
            "games_per_opponent": args.games_per_pair,
        },
    )

    games_per_pair = args.games_per_pair or profile.games_per_opponent

    ga_weights = load_weights(args.weights_file)
    evaluator = TicTacToeEvaluator(
        n=profile.n,
        altura=profile.altura,
        games_per_opponent=profile.games_per_opponent,
    )

    participants = [
        {"name": "preset_balanceado", "preset": "balanceado"},
        {"name": "preset_defensivo", "preset": "defensivo"},
        {"name": "preset_agresivo", "preset": "agresivo"},
        {"name": "ga_best", "weights": ga_weights},
    ]

    stats = evaluator.run_round_robin(participants, games_per_pair=games_per_pair)
    rows = sorted(stats.values(), key=lambda r: (r["points"], r["wins"]), reverse=True)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    reports_dir = os.path.join(args.output_dir, "reports")
    os.makedirs(reports_dir, exist_ok=True)

    csv_path = os.path.join(reports_dir, "comparison_{}.csv".format(ts))
    _write_table(csv_path, rows)

    summary_path = os.path.join(reports_dir, "comparison_summary_{}.json".format(ts))
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "n": profile.n,
                "altura": profile.altura,
                "games_per_pair": games_per_pair,
                "weights_file": args.weights_file,
                "table": rows,
                "notes": {
                    "crossing_agent_status": "no_apto_para_optimizar_AgenteTresEnRaya",
                    "reason": [
                        "fitness sintetica no ligada a resultados de juego",
                        "genes no mapeados a pesos_eval",
                        "efectos laterales al importar por ejecucion automatica",
                    ],
                },
            },
            f,
            indent=2,
            sort_keys=True,
        )

    print("Comparacion finalizada")
    print("n={} altura={} games_per_pair={}".format(profile.n, profile.altura, games_per_pair))
    print("Tabla exportada en: {}".format(csv_path))
    print("Resumen exportado en: {}".format(summary_path))
    print("Ranking:")
    for idx, row in enumerate(rows, start=1):
        print(
            "{}. {} -> pts={} W-D-L={}-{}-{} avg_pts={:.3f} win_rate={:.3f}".format(
                idx,
                row["agent"],
                row["points"],
                row["wins"],
                row["draws"],
                row["losses"],
                row["avg_points"],
                row["win_rate"],
            )
        )


if __name__ == "__main__":
    main()
