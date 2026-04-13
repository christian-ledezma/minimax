#################################################################
# Nombre      : Entorno                                         #
# Version     : 0.05.03.2017                                    #
# Autor       : Victor Estevez                                  #
# Descripcion : Clase Agentes con Adversarios                   #
##################################################################


from AgenteIA.Agente import Agente
from collections import namedtuple
import time


ElEstado = namedtuple('ElEstado', 'jugador, get_utilidad, tablero, movidas')


class AgenteJugador(Agente):

    def __init__(self, altura=3):
        Agente.__init__(self)
        self.estado = None
        self.juego = None
        self.utilidad = None
        self.tecnica = None
        self.altura = altura
        self.imprimir_tiempo = True
        self.metricas_ultimo_turno = {
            'tecnica': None,
            'nodos': 0,
            'podas': 0,
            'profundidad_max': 0,
            'score': None,
            'tiempo_seg': 0.0
        }
        self.metricas_totales = {
            'nodos': 0,
            'podas': 0,
            'turnos': 0,
            'tiempo_seg': 0.0
        }

    def _guardar_metricas_turno(self, tecnica, nodos, podas, profundidad_max, score):
        self.metricas_ultimo_turno = {
            'tecnica': tecnica,
            'nodos': nodos,
            'podas': podas,
            'profundidad_max': profundidad_max,
            'score': score,
            'tiempo_seg': 0.0
        }
        self.metricas_totales['nodos'] += nodos
        self.metricas_totales['podas'] += podas
        self.metricas_totales['turnos'] += 1

    def _registrar_tiempo_turno(self, tiempo_seg):
        self.metricas_ultimo_turno['tiempo_seg'] = tiempo_seg
        self.metricas_totales['tiempo_seg'] += tiempo_seg

    def jugadas(self, estado):
        raise Exception("Error: No se implemento")

    def get_utilidad(self, estado, jugador):
        raise Exception("Error: No se implemento")

    def testTerminal(self, estado):
        return not self.jugadas(estado)

    def getResultado(self, estado, m):
        raise Exception("Error: No se implemento")

    def minimax(self, estado):
        metricas = {'nodos': 0, 'profundidad_max': 0}

        def valorMax(e, profundidad):
            metricas['nodos'] += 1
            metricas['profundidad_max'] = max(metricas['profundidad_max'], profundidad)
            if self.testTerminal(e):
                return self.get_utilidad(e, self.estado.jugador)
            v = -float('inf')
            for a in self.jugadas(e):
                v = max(v, valorMin(self.getResultado(e, a), profundidad + 1))
            return v

        def valorMin(e, profundidad):
            metricas['nodos'] += 1
            metricas['profundidad_max'] = max(metricas['profundidad_max'], profundidad)
            if self.testTerminal(e):
                return self.get_utilidad(e, self.estado.jugador)
            v = float('inf')
            for a in self.jugadas(e):
                v = min(v, valorMax(self.getResultado(e, a), profundidad + 1))
            return v

        mejor_accion = None
        mejor_score = -float('inf')
        for a in self.jugadas(estado):
            score = valorMin(self.getResultado(estado, a), 1)
            if score > mejor_score:
                mejor_score = score
                mejor_accion = a

        self._guardar_metricas_turno("minimax", metricas['nodos'], 0, metricas['profundidad_max'], mejor_score)
        return mejor_accion

    def podaAlphaBeta(self, estado):
        jugador = estado.jugador
        metricas = {'nodos': 0, 'podas': 0, 'profundidad_max': 0}

        def max_value(e, alpha, betita, profundidad):
            metricas['nodos'] += 1
            metricas['profundidad_max'] = max(metricas['profundidad_max'], profundidad)
            if self.testTerminal(e):
                return self.get_utilidad(e, jugador)
            vm = -float('inf')
            for j in self.jugadas(e):
                vm = max(vm, min_value(self.getResultado(e, j), alpha, betita, profundidad + 1))
                if vm >= betita:
                    metricas['podas'] += 1
                    return vm
                alpha = max(alpha, vm)
            return vm

        def min_value(e, alpha, betita, profundidad):
            metricas['nodos'] += 1
            metricas['profundidad_max'] = max(metricas['profundidad_max'], profundidad)
            if self.testTerminal(e):
                return self.get_utilidad(e, jugador)
            vm = float('inf')
            for j in self.jugadas(e):
                vm = min(vm, max_value(self.getResultado(e, j), alpha, betita, profundidad + 1))
                if vm <= alpha:
                    metricas['podas'] += 1
                    return vm
                betita = min(betita, vm)
            return vm

        mejor_score = -float('inf')
        beta = float('inf')
        mejor_accion = None
        for a in self.jugadas(estado):
            v = min_value(self.getResultado(estado, a), mejor_score, beta, 1)
            if v > mejor_score:
                mejor_score = v
                mejor_accion = a

        self._guardar_metricas_turno("podaalfabeta", metricas['nodos'], metricas['podas'], metricas['profundidad_max'], mejor_score)
        return mejor_accion


    def funcion_evaluacion(self, estado):
        raise Exception("no se implemento")

    def podaAlphaBeta_eval(self, estado):
        jugador = estado.jugador
        metricas = {'nodos': 0, 'podas': 0, 'profundidad_max': 0}

        def max_value(e, alpha, betita, profundidad):
            metricas['nodos'] += 1
            metricas['profundidad_max'] = max(metricas['profundidad_max'], profundidad)
            if self.testTerminal(e):
                return self.get_utilidad(e, jugador)
            if profundidad >= self.altura:
                return self.funcion_evaluacion(e)

            vm = -float('inf')
            for j in self.jugadas(e):
                vm = max(vm, min_value(self.getResultado(e, j), alpha, betita, profundidad + 1))
                if vm >= betita:
                    metricas['podas'] += 1
                    return vm
                alpha = max(alpha, vm)
            return vm

        def min_value(e, alpha, betita, profundidad):
            metricas['nodos'] += 1
            metricas['profundidad_max'] = max(metricas['profundidad_max'], profundidad)
            if self.testTerminal(e):
                return self.get_utilidad(e, jugador)
            if profundidad >= self.altura:
                return self.funcion_evaluacion(e)
            vm = float('inf')
            for j in self.jugadas(e):
                vm = min(vm, max_value(self.getResultado(e, j), alpha, betita, profundidad + 1))
                if vm <= alpha:
                    metricas['podas'] += 1
                    return vm
                betita = min(betita, vm)
            return vm

        mejor_score = -float('inf')
        beta = float('inf')
        mejor_accion = None
        for a in self.jugadas(estado):
            v = min_value(self.getResultado(estado, a), mejor_score, beta, 1)
            if v > mejor_score:
                mejor_score = v
                mejor_accion = a

        self._guardar_metricas_turno("fun_eval", metricas['nodos'], metricas['podas'], metricas['profundidad_max'], mejor_score)
        return mejor_accion

    def expectimax(self, estado, profundidad, es_turno_jugador):
        if self.testTerminal(estado) or profundidad == self.max_profundidad:
            return self.funcion_evaluacion(estado)

        if es_turno_jugador:
            max_valor = -float('inf')
            for movida in self.jugadas(estado):
                nuevo_estado = self.getResultado(estado, movida)
                valor = self.expectimax(nuevo_estado, profundidad + 1, False)
                max_valor = max(max_valor, valor)
            return max_valor
        else:
            suma_valores = 0
            jugadas = self.jugadas(estado)
            probabilidad = 1 / len(jugadas)  # Supone que cada movimiento es igualmente probable

            for movida in jugadas:
                nuevo_estado = self.getResultado(estado, movida)
                valor = self.expectimax(nuevo_estado, profundidad + 1, True)
                suma_valores += valor * probabilidad

            return suma_valores

    def expectiminimax(self, estado, profundidad, es_turno_jugador):
        if self.testTerminal(estado) or profundidad == self.max_profundidad:
            return self.funcion_evaluacion(estado)

        if es_turno_jugador:  # Nodo de Maximización (turno del jugador)
            max_valor = -float('inf')
            for movida in self.jugadas(estado):
                nuevo_estado = self.getResultado(estado, movida)
                valor = self.expectiminimax(nuevo_estado, profundidad + 1, False)
                max_valor = max(max_valor, valor)
            return max_valor

        else:  # Nodo de Minimización o Expectación (turno del oponente o azar)
            if self.es_nodo_minimizacion(estado):
                min_valor = float('inf')
                for movida in self.jugadas(estado):
                    nuevo_estado = self.getResultado(estado, movida)
                    valor = self.expectiminimax(nuevo_estado, profundidad + 1, True)
                    min_valor = min(min_valor, valor)
                return min_valor
            else:
                suma_valores = 0
                jugadas = self.jugadas(estado)
                probabilidad = 1 / len(jugadas)  # Supone que cada movimiento es igualmente probable

                for movida in jugadas:
                    nuevo_estado = self.getResultado(estado, movida)
                    valor = self.expectiminimax(nuevo_estado, profundidad + 1, True)
                    suma_valores += valor * probabilidad

                return suma_valores
            
    def mide_tiempo(funcion):
        def funcion_medida(*args, **kwards):
            inicio = time.time()
            c = funcion(*args, **kwards)
            tiempo = time.time() - inicio
            if args and hasattr(args[0], '_registrar_tiempo_turno'):
                args[0]._registrar_tiempo_turno(tiempo)
            if args and getattr(args[0], 'imprimir_tiempo', True):
                print("Tiempo de ejecucion: ", tiempo)
            return c

        return funcion_medida

    @mide_tiempo
    def programa(self):
        if self.tecnica == "minimax":
            self.set_acciones(self.minimax(self.estado))
        elif self.tecnica == "podaalfabeta":
            self.set_acciones(self.podaAlphaBeta(self.estado))
        elif self.tecnica == "fun_eval":
            self.set_acciones(self.podaAlphaBeta_eval(self.estado))
