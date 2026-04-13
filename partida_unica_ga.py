import argparse
import os

from AgenteTresEnRaya import AgenteTresEnRaya
from Tablero import Tablero
from ga_weights_store import load_weights


def crear_ia(n, etiqueta, altura, preset=None, pesos=None, imprimir_tiempo=True):
    ia = AgenteTresEnRaya(n)
    ia.tecnica = "fun_eval"
    ia.altura = altura
    ia.etiqueta = etiqueta
    ia.preset = preset or "ga_personalizado"
    ia.imprimir_tiempo = imprimir_tiempo

    if preset:
        ia.usar_preset_pesos(preset)
    if pesos:
        ia.pesos_eval.update(pesos)
    return ia


def ejecutar_partida_ga_vs_preset(
    n,
    altura,
    preset_rival,
    ruta_pesos,
    ga_como="X",
    verbose=True,
):
    if not os.path.exists(ruta_pesos):
        raise FileNotFoundError(
            "No se encontro archivo de pesos GA en: {}\n"
            "Primero ejecuta: python train_ga_weights.py --profile rapido".format(ruta_pesos)
        )

    pesos_ga = load_weights(ruta_pesos)

    tablero = Tablero(n, verbose=verbose)
    ia_ga = crear_ia(
        n=n,
        etiqueta="IA_GA_best",
        altura=altura,
        preset=None,
        pesos=pesos_ga,
        imprimir_tiempo=verbose,
    )
    ia_rival = crear_ia(
        n=n,
        etiqueta="IA_{}_preset".format(preset_rival),
        altura=altura,
        preset=preset_rival,
        pesos=None,
        imprimir_tiempo=verbose,
    )

    if ga_como.upper() == "X":
        tablero.insertar(ia_ga)
        tablero.insertar(ia_rival)
        etiqueta_x, etiqueta_o = ia_ga.etiqueta, ia_rival.etiqueta
    else:
        tablero.insertar(ia_rival)
        tablero.insertar(ia_ga)
        etiqueta_x, etiqueta_o = ia_rival.etiqueta, ia_ga.etiqueta

    tablero.run()

    utilidad = tablero.juegoActual.get_utilidad
    if utilidad > 0:
        ganador = etiqueta_x
    elif utilidad < 0:
        ganador = etiqueta_o
    else:
        ganador = "Empate"

    return {
        "ganador": ganador,
        "ga_como": ga_como.upper(),
        "preset_rival": preset_rival,
        "ruta_pesos": ruta_pesos,
        "resumen": tablero.obtener_resumen_metricas(),
    }


def _parse_args():
    parser = argparse.ArgumentParser(
        description="Partida unica: mejor IA GA vs preset baseline"
    )
    parser.add_argument("--n", type=int, default=4)
    parser.add_argument("--altura", type=int, default=2)
    parser.add_argument(
        "--preset-rival",
        choices=["balanceado", "defensivo", "agresivo"],
        default="defensivo",
    )
    parser.add_argument("--ga-como", choices=["X", "O", "x", "o"], default="X")
    parser.add_argument(
        "--weights-file",
        default=os.path.join(
            os.path.dirname(__file__), "ga_outputs", "weights", "best_latest.json"
        ),
    )
    return parser.parse_args()


if __name__ == "__main__":
    # Uso mas simple (sin parametros): python partida_unica_ga.py
    args = _parse_args()

    resultado = ejecutar_partida_ga_vs_preset(
        n=args.n,
        altura=args.altura,
        preset_rival=args.preset_rival,
        ruta_pesos=args.weights_file,
        ga_como=args.ga_como,
        verbose=True,
    )

    print("\n=== Resultado partida GA demo ===")
    print("Ganador: {}".format(resultado["ganador"]))
    print("GA jugo como: {}".format(resultado["ga_como"]))
    print("Rival preset: {}".format(resultado["preset_rival"]))
    print("Pesos usados: {}".format(resultado["ruta_pesos"]))
