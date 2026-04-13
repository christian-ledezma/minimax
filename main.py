import csv
import os

from AgenteTresEnRaya import AgenteTresEnRaya
from Tablero import Tablero
from HumanoTresEnRaya import HumanoTresEnRaya


def crear_ia(n, preset, altura, etiqueta, imprimir_tiempo=True):
    ia = AgenteTresEnRaya(n)
    ia.tecnica = "fun_eval"
    ia.altura = altura
    ia.usar_preset_pesos(preset)
    ia.etiqueta = etiqueta
    ia.preset = preset
    ia.imprimir_tiempo = imprimir_tiempo
    return ia


def ejecutar_partida_ia_vs_ia(n, config_x, config_o, verbose=True):
    tablero = Tablero(n, verbose=verbose)
    ia_x = crear_ia(n, config_x['preset'], config_x['altura'], config_x['etiqueta'], imprimir_tiempo=verbose)
    ia_o = crear_ia(n, config_o['preset'], config_o['altura'], config_o['etiqueta'], imprimir_tiempo=verbose)

    tablero.insertar(ia_x)
    tablero.insertar(ia_o)
    tablero.run()

    utilidad = tablero.juegoActual.get_utilidad
    if utilidad > 0:
        ganador_simbolo = 'X'
        ganador_etiqueta = config_x['etiqueta']
    elif utilidad < 0:
        ganador_simbolo = 'O'
        ganador_etiqueta = config_o['etiqueta']
    else:
        ganador_simbolo = 'Empate'
        ganador_etiqueta = 'Empate'

    return {
        'ganador_simbolo': ganador_simbolo,
        'ganador_etiqueta': ganador_etiqueta,
        'resumen': tablero.obtener_resumen_metricas()
    }


def exportar_resultados_csv(ruta_csv, filas):
    if not filas:
        return

    campos = [
        'partida', 'rol', 'etiqueta', 'preset', 'resultado', 'ganador',
        'turnos', 'nodos', 'podas', 'tiempo_seg',
        'nodos_por_turno', 'podas_por_turno', 'tiempo_por_turno'
    ]

    with open(ruta_csv, 'w', newline='') as archivo:
        writer = csv.DictWriter(archivo, fieldnames=campos)
        writer.writeheader()
        writer.writerows(filas)


def imprimir_tabla_global(acumulado):
    print("\n=== Resumen global del torneo ===")
    print("Agente | V | D | E | Turnos | Nodos | Podas | Tiempo(s) | Nodos/turno | Podas/turno | Tiempo/turno(s)")
    print("-" * 110)
    for etiqueta, datos in acumulado.items():
        turnos = datos['turnos']
        nodos_por_turno = (datos['nodos'] / turnos) if turnos else 0.0
        podas_por_turno = (datos['podas'] / turnos) if turnos else 0.0
        tiempo_por_turno = (datos['tiempo_seg'] / turnos) if turnos else 0.0
        print("{:<18} {:>2} {:>2} {:>2} {:>7} {:>8} {:>7} {:>10.3f} {:>12.2f} {:>12.2f} {:>16.4f}".format(
            etiqueta,
            datos['victorias'],
            datos['derrotas'],
            datos['empates'],
            turnos,
            datos['nodos'],
            datos['podas'],
            datos['tiempo_seg'],
            nodos_por_turno,
            podas_por_turno,
            tiempo_por_turno
        ))


def ejecutar_torneo_ia_vs_ia(n, partidas, config_a, config_b, ruta_csv):
    acumulado = {
        config_a['etiqueta']: {'victorias': 0, 'derrotas': 0, 'empates': 0, 'turnos': 0, 'nodos': 0, 'podas': 0, 'tiempo_seg': 0.0},
        config_b['etiqueta']: {'victorias': 0, 'derrotas': 0, 'empates': 0, 'turnos': 0, 'nodos': 0, 'podas': 0, 'tiempo_seg': 0.0}
    }
    filas_csv = []

    for numero_partida in range(1, partidas + 1):
        if numero_partida % 2 == 1:
            config_x, config_o = config_a, config_b
        else:
            config_x, config_o = config_b, config_a

        resultado = ejecutar_partida_ia_vs_ia(n, config_x, config_o, verbose=False)
        ganador = resultado['ganador_etiqueta']
        resumen = {fila['etiqueta']: fila for fila in resultado['resumen']}

        for rol, config in (('X', config_x), ('O', config_o)):
            etiqueta = config['etiqueta']
            fila = resumen.get(etiqueta, {
                'turnos': 0,
                'nodos': 0,
                'podas': 0,
                'tiempo_seg': 0.0,
                'nodos_por_turno': 0.0,
                'podas_por_turno': 0.0,
                'tiempo_por_turno': 0.0
            })

            if ganador == 'Empate':
                estado = 'empate'
                acumulado[etiqueta]['empates'] += 1
            elif ganador == etiqueta:
                estado = 'victoria'
                acumulado[etiqueta]['victorias'] += 1
            else:
                estado = 'derrota'
                acumulado[etiqueta]['derrotas'] += 1

            acumulado[etiqueta]['turnos'] += fila['turnos']
            acumulado[etiqueta]['nodos'] += fila['nodos']
            acumulado[etiqueta]['podas'] += fila['podas']
            acumulado[etiqueta]['tiempo_seg'] += fila['tiempo_seg']

            filas_csv.append({
                'partida': numero_partida,
                'rol': rol,
                'etiqueta': etiqueta,
                'preset': config['preset'],
                'resultado': estado,
                'ganador': ganador,
                'turnos': fila['turnos'],
                'nodos': fila['nodos'],
                'podas': fila['podas'],
                'tiempo_seg': round(fila['tiempo_seg'], 6),
                'nodos_por_turno': round(fila['nodos_por_turno'], 6),
                'podas_por_turno': round(fila['podas_por_turno'], 6),
                'tiempo_por_turno': round(fila['tiempo_por_turno'], 6)
            })

        print("Partida {:02d}: X={} vs O={} -> ganador={}".format(
            numero_partida,
            config_x['etiqueta'],
            config_o['etiqueta'],
            ganador
        ))

    imprimir_tabla_global(acumulado)
    exportar_resultados_csv(ruta_csv, filas_csv)
    print("CSV exportado en: {}".format(ruta_csv))

if __name__ == "__main__":
    modo_juego = "torneo_ia_vs_ia"  # Opciones: "humano_vs_ia", "ia_vs_ia", "torneo_ia_vs_ia"
    n = 4
    partidas_torneo = 20

    config_agresivo = {'etiqueta': 'IA_A_agresivo', 'preset': 'agresivo', 'altura': 2}
    config_defensivo = {'etiqueta': 'IA_B_defensivo', 'preset': 'defensivo', 'altura': 2}

    if modo_juego == "humano_vs_ia":
        tablero = Tablero(n, verbose=True)
        luis = HumanoTresEnRaya(n)
        juan = crear_ia(n, preset='balanceado', altura=2, etiqueta='IA_balanceada', imprimir_tiempo=True)

        # Ajustes finos opcionales.
        # juan.pesos_eval['amenaza_rival'] = 160
        # juan.pesos_eval['linea_factor'] = 7

        tablero.insertar(luis)
        tablero.insertar(juan)
        tablero.run()

    elif modo_juego == "ia_vs_ia":
        resultado = ejecutar_partida_ia_vs_ia(n, config_agresivo, config_defensivo, verbose=True)
        print("Ganador de la partida: {}".format(resultado['ganador_etiqueta']))

    elif modo_juego == "torneo_ia_vs_ia":
        ruta_csv = os.path.join(os.path.dirname(__file__), 'resultados_torneo.csv')
        ejecutar_torneo_ia_vs_ia(n, partidas_torneo, config_agresivo, config_defensivo, ruta_csv)

    else:
        raise ValueError("modo_juego invalido. Usa 'humano_vs_ia', 'ia_vs_ia' o 'torneo_ia_vs_ia'.")
