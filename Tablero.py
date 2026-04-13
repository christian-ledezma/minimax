from AgenteIA.Entorno import Entorno
from AgenteIA.AgenteJugador import ElEstado


class Tablero(Entorno):

    def __init__(self, n=3, verbose=True):
        Entorno.__init__(self)
        movidas = [(x, y, z) for x in range(1, n + 1) for y in range(1, n + 1) for z in range(1, n + 1)]
        self.juegoActual = ElEstado(jugador='X', get_utilidad=0, tablero={}, movidas=movidas)
        self._resumen_impreso = False
        self.verbose = verbose

    def obtener_resumen_metricas(self):
        resumen = []
        for idx, agente in enumerate(self.get_agentes(), start=1):
            metricas = getattr(agente, 'metricas_totales', None)
            if not metricas:
                continue

            turnos = metricas.get('turnos', 0)
            nodos = metricas.get('nodos', 0)
            podas = metricas.get('podas', 0)
            tiempo = metricas.get('tiempo_seg', 0.0)

            resumen.append({
                'indice': idx,
                'etiqueta': getattr(agente, 'etiqueta', agente.__class__.__name__),
                'turnos': turnos,
                'nodos': nodos,
                'podas': podas,
                'tiempo_seg': tiempo,
                'nodos_por_turno': (nodos / turnos) if turnos else 0.0,
                'podas_por_turno': (podas / turnos) if turnos else 0.0,
                'tiempo_por_turno': (tiempo / turnos) if turnos else 0.0
            })
        return resumen

    def _imprimir_resumen_metricas(self):
        if self._resumen_impreso:
            return
        self._resumen_impreso = True
        print("=== Tabla comparativa de metricas ===")
        print("Agente | Turnos | Nodos | Podas | Tiempo(s) | Nodos/turno | Podas/turno | Tiempo/turno(s)")
        print("-" * 95)
        for fila in self.obtener_resumen_metricas():
            print("{:<22} {:>6} {:>8} {:>7} {:>10.3f} {:>12.2f} {:>12.2f} {:>16.4f}".format(
                fila['etiqueta'],
                fila['turnos'],
                fila['nodos'],
                fila['podas'],
                fila['tiempo_seg'],
                fila['nodos_por_turno'],
                fila['podas_por_turno'],
                fila['tiempo_por_turno']
            ))

    def get_percepciones(self, agente):
        agente.estado = self.juegoActual
        if agente.estado.movidas:
            agente.programa()
        if agente.testTerminal(agente.getResultado(self.juegoActual, agente.get_acciones())):
            for a in self.get_agentes():
                a.inhabilitar()

    def ejecutar(self, agente):
        jugador_turno = self.juegoActual.jugador
        accion = agente.get_acciones()
        siguiente_estado = agente.getResultado(self.juegoActual, accion)

        evaluacion = "n/a"
        try:
            evaluacion = agente.funcion_evaluacion(siguiente_estado)
        except Exception:
            pass

        metricas_turno = getattr(agente, 'metricas_ultimo_turno', {})
        tecnica = metricas_turno.get('tecnica', 'n/a')
        nodos = metricas_turno.get('nodos', 0)
        podas = metricas_turno.get('podas', 0)
        prof = metricas_turno.get('profundidad_max', 0)
        score = metricas_turno.get('score', 'n/a')

        if self.verbose:
            print("[Turno {}] {} juega {} | eval={} | tecnica={} score={} nodos={} podas={} prof_max={}".format(
                jugador_turno,
                agente.__class__.__name__,
                accion,
                evaluacion,
                tecnica,
                score,
                nodos,
                podas,
                prof
            ))

        self.juegoActual = siguiente_estado
        if self.verbose:
            agente.mostrar(self.juegoActual)
        resul = self.juegoActual.get_utilidad
        if resul != 0:
            if self.verbose:
                if resul > 0:
                    print("Victoria para X")
                else:
                    print("Victoria para O")
            if self.verbose:
                self._imprimir_resumen_metricas()
            agente.vive = False
        elif len(self.juegoActual.movidas) == 0:
            if self.verbose:
                print("Empate")
            if self.verbose:
                self._imprimir_resumen_metricas()
