import argparse
import csv
import json
import os
from datetime import datetime

from ga_profiles import apply_overrides, get_profile
from ga_tictactoe_engine import GATicTacToeEngine
from ga_weights_store import save_generation_snapshot, save_weights


def _write_history_csv(path, history):
    fields = [
        "generation",
        "best_fitness",
        "avg_fitness",
        "best_points",
        "best_wins",
        "best_draws",
        "best_losses",
        "diversity",
    ]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in history:
            writer.writerow({k: row.get(k) for k in fields})


def _parse_args():
    parser = argparse.ArgumentParser(description="Entrena pesos de AgenteTresEnRaya con GA")
    parser.add_argument("--profile", default="rapido", choices=["rapido", "medio", "extenso"])
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--population", type=int, default=None)
    parser.add_argument("--generations", type=int, default=None)
    parser.add_argument("--elite", type=int, default=None)
    parser.add_argument("--tournament", type=int, default=None)
    parser.add_argument("--mutation-rate", type=float, default=None)
    parser.add_argument("--mutation-scale", type=float, default=None)
    parser.add_argument("--games-per-opponent", type=int, default=None)
    parser.add_argument("--n", type=int, default=None)
    parser.add_argument("--altura", type=int, default=None)
    parser.add_argument("--output-dir", default=os.path.join(os.path.dirname(__file__), "ga_outputs"))
    return parser.parse_args()


def main():
    args = _parse_args()
    profile = get_profile(args.profile)

    profile = apply_overrides(
        profile,
        {
            "population_size": args.population,
            "generations": args.generations,
            "elite_size": args.elite,
            "tournament_size": args.tournament,
            "mutation_rate": args.mutation_rate,
            "mutation_scale": args.mutation_scale,
            "games_per_opponent": args.games_per_opponent,
            "n": args.n,
            "altura": args.altura,
            "seed": args.seed,
        },
    )

    os.makedirs(args.output_dir, exist_ok=True)
    weights_dir = os.path.join(args.output_dir, "weights")
    history_dir = os.path.join(args.output_dir, "history")
    reports_dir = os.path.join(args.output_dir, "reports")
    os.makedirs(weights_dir, exist_ok=True)
    os.makedirs(history_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)

    effective_seed = profile.seed if args.seed is None else args.seed
    engine = GATicTacToeEngine(profile=profile, seed=effective_seed)
    result = engine.run()

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    best_latest_path = os.path.join(weights_dir, "best_latest.json")
    best_snapshot_path = os.path.join(weights_dir, "best_{}.json".format(ts))

    meta = {
        "profile": profile.name,
        "seed": effective_seed,
        "n": profile.n,
        "altura": profile.altura,
        "population_size": profile.population_size,
        "generations": profile.generations,
        "games_per_opponent": profile.games_per_opponent,
        "best_fitness": result.best_metrics.fitness,
        "best_points": result.best_metrics.points,
        "best_record": {
            "wins": result.best_metrics.wins,
            "draws": result.best_metrics.draws,
            "losses": result.best_metrics.losses,
            "games": result.best_metrics.games,
        },
    }

    save_weights(best_latest_path, result.best_weights, meta=meta)
    save_weights(best_snapshot_path, result.best_weights, meta=meta)

    for row in result.history:
        save_generation_snapshot(
            weights_dir,
            generation=row["generation"],
            weights=row["best_weights"],
            fitness=row["best_fitness"],
            extra_meta={"profile": profile.name, "seed": effective_seed},
        )

    history_csv_path = os.path.join(history_dir, "history_{}.csv".format(ts))
    _write_history_csv(history_csv_path, result.history)

    summary_path = os.path.join(reports_dir, "train_summary_{}.json".format(ts))
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "meta": meta,
                "best_weights": result.best_weights,
                "history_last": result.history[-1] if result.history else {},
                "artifacts": {
                    "best_latest": best_latest_path,
                    "best_snapshot": best_snapshot_path,
                    "history_csv": history_csv_path,
                },
            },
            f,
            indent=2,
            sort_keys=True,
        )

    print("Entrenamiento finalizado")
    print("Perfil: {} | seed={} | n={} | altura={}".format(profile.name, effective_seed, profile.n, profile.altura))
    print(
        "Mejor fitness={:.6f} | puntos={} | W-D-L={}-{}-{}".format(
            result.best_metrics.fitness,
            result.best_metrics.points,
            result.best_metrics.wins,
            result.best_metrics.draws,
            result.best_metrics.losses,
        )
    )
    print("Pesos guardados en: {}".format(best_latest_path))
    print("Resumen guardado en: {}".format(summary_path))


if __name__ == "__main__":
    main()
