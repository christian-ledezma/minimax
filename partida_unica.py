from main import crear_ia, ejecutar_partida_ia_vs_ia
from Tablero import Tablero
from HumanoTresEnRaya import HumanoTresEnRaya


if __name__ == "__main__":
    # Archivo dedicado a jugar una sola partida viendo todo el detalle.
    modo_juego = "ia_vs_ia"  # Opciones: "humano_vs_ia", "ia_vs_ia"
    n = 4

    config_x = {'etiqueta': 'IA_A_agresivo', 'preset': 'agresivo', 'altura': 2}
    config_o = {'etiqueta': 'IA_B_defensivo', 'preset': 'defensivo', 'altura': 2}

    if modo_juego == "humano_vs_ia":
        tablero = Tablero(n, verbose=True)
        humano = HumanoTresEnRaya(n)
        ia = crear_ia(n, preset='balanceado', altura=2, etiqueta='IA_balanceada', imprimir_tiempo=True)

        tablero.insertar(humano)
        tablero.insertar(ia)
        tablero.run()

    elif modo_juego == "ia_vs_ia":
        resultado = ejecutar_partida_ia_vs_ia(n, config_x, config_o, verbose=True)
        print("Ganador de la partida: {}".format(resultado['ganador_etiqueta']))

    else:
        raise ValueError("modo_juego invalido. Usa 'humano_vs_ia' o 'ia_vs_ia'.")
