from AgenteIA.AgenteJugador import AgenteJugador
from AgenteIA.AgenteJugador import ElEstado


class AgenteTresEnRaya(AgenteJugador):

    def __init__(self, n=3):
        AgenteJugador.__init__(self)
        self.n = n
        self.h = n
        self.v = n
        self.p = n
        self.k = n
        self.direcciones = self._direcciones_principales_3d()
        self.lineas_ganadoras = self._generar_lineas_ganadoras()
        self.celdas_centro = self._generar_celdas_centro()
        self.esquinas = [(x, y, z) for x in (1, self.n) for y in (1, self.n) for z in (1, self.n)]
        # Pesos editables para ajustar el estilo de juego.
        self.pesos_eval = {
            'terminal_gana': 100000,
            'terminal_pierde': -100000,
            'linea_factor': 4,
            'linea_enemiga_factor': 5,
            'linea_exponente': 3,
            'linea_vacia_bonus': 1,
            'linea_vacia_penal': 2,
            'amenaza_propia': 90,
            'amenaza_rival': 110,
            'doble_amenaza_propia': 35,
            'doble_amenaza_rival': 45,
            'centro': 6,
            'esquina': 2,
            'iniciativa': 1
        }
        self.presets_eval = {
            'balanceado': dict(self.pesos_eval),
            'defensivo': {
                'linea_factor': 3,
                'linea_enemiga_factor': 6,
                'amenaza_propia': 80,
                'amenaza_rival': 140,
                'doble_amenaza_propia': 30,
                'doble_amenaza_rival': 60,
                'centro': 8,
                'esquina': 2,
                'iniciativa': 1
            },
            'agresivo': {
                'linea_factor': 6,
                'linea_enemiga_factor': 4,
                'amenaza_propia': 120,
                'amenaza_rival': 95,
                'doble_amenaza_propia': 55,
                'doble_amenaza_rival': 35,
                'centro': 5,
                'esquina': 3,
                'iniciativa': 2
            }
        }

    def usar_preset_pesos(self, nombre):
        nombre = nombre.lower()
        if nombre not in self.presets_eval:
            disponibles = sorted(self.presets_eval.keys())
            raise ValueError("Preset no valido: {}. Disponibles: {}".format(nombre, disponibles))

        self.pesos_eval.update(self.presets_eval[nombre])

    def _direcciones_principales_3d(self):
        direcciones = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if dx == 0 and dy == 0 and dz == 0:
                        continue
                    if dx > 0 or (dx == 0 and dy > 0) or (dx == 0 and dy == 0 and dz > 0):
                        direcciones.append((dx, dy, dz))
        return direcciones

    def _esta_en_limites(self, x, y, z):
        return 1 <= x <= self.n and 1 <= y <= self.n and 1 <= z <= self.n

    def _generar_lineas_ganadoras(self):
        lineas = []
        for x in range(1, self.n + 1):
            for y in range(1, self.n + 1):
                for z in range(1, self.n + 1):
                    for dx, dy, dz in self.direcciones:
                        fin_x = x + (self.k - 1) * dx
                        fin_y = y + (self.k - 1) * dy
                        fin_z = z + (self.k - 1) * dz
                        if not self._esta_en_limites(fin_x, fin_y, fin_z):
                            continue
                        linea = []
                        for paso in range(self.k):
                            linea.append((x + paso * dx, y + paso * dy, z + paso * dz))
                        lineas.append(linea)
        return lineas

    def _generar_celdas_centro(self):
        if self.n % 2 == 1:
            c = (self.n + 1) // 2
            return [(c, c, c)]
        c1 = self.n // 2
        c2 = c1 + 1
        return [(x, y, z) for x in (c1, c2) for y in (c1, c2) for z in (c1, c2)]

    def jugadas(self, estado):
        return estado.movidas

    def getResultado(self, estado, m):
        if m not in estado.movidas:
            return ElEstado(jugador=('O' if estado.jugador == 'X' else 'X'),
                            get_utilidad=self.computa_utilidad(estado.tablero, m, estado.jugador),
                            tablero=estado.tablero, movidas=estado.movidas)
        tablero = estado.tablero.copy()
        tablero[m] = estado.jugador
        movidas = list(estado.movidas)
        movidas.remove(m)
        return ElEstado(jugador=('O' if estado.jugador == 'X' else 'X'),
                        get_utilidad=self.computa_utilidad(tablero, m, estado.jugador),
                        tablero=tablero, movidas=movidas)

    def get_utilidad(self, estado, jugador):
        return estado.get_utilidad if jugador == 'X' else -estado.get_utilidad

    def testTerminal(self, estado):
        return estado.get_utilidad != 0 or len(estado.movidas) == 0

    def mostrar(self, estado):
        tablero = estado.tablero
        for z in range(1, self.p + 1):
            print("Plano z={}".format(z))
            for x in range(1, self.h + 1):
                for y in range(1, self.v + 1):
                    print(tablero.get((x, y, z), '.') + " ", end="")
                print()
            print()

    def computa_utilidad(self, tablero, m, jugador):
        for direccion in self.direcciones:
            if self.en_raya(tablero, m, jugador, direccion):
                return +1 if jugador == 'X' else -1
        return 0

    def en_raya(self, tablero, m, jugador, delta_xyz):
        (delta_x, delta_y, delta_z) = delta_xyz
        x, y, z = m
        n = 0
        while tablero.get((x, y, z)) == jugador:
            n += 1
            x, y, z = x + delta_x, y + delta_y, z + delta_z
        x, y, z = m
        while tablero.get((x, y, z)) == jugador:
            n += 1
            x, y, z = x - delta_x, y - delta_y, z - delta_z
        n -= 1
        return n >= self.k
        
    def funcion_evaluacion(self, estado):
        # Evaluamos desde la perspectiva del agente en el estado raiz.
        jugador_agente = self.estado.jugador if self.estado else estado.jugador
        rival = 'O' if jugador_agente == 'X' else 'X'

        pesos_eval = self.pesos_eval

        if estado.get_utilidad != 0:
            if (estado.get_utilidad > 0 and jugador_agente == 'X') or (estado.get_utilidad < 0 and jugador_agente == 'O'):
                return pesos_eval['terminal_gana']
            return pesos_eval['terminal_pierde']

        tablero = estado.tablero
        puntaje = 0

        amenazas_estructurales_agente = 0
        amenazas_estructurales_rival = 0

        for linea in self.lineas_ganadoras:
            fichas_agente = 0
            fichas_rival = 0
            vacias = 0
            for pos in linea:
                marca = tablero.get(pos)
                if marca == jugador_agente:
                    fichas_agente += 1
                elif marca == rival:
                    fichas_rival += 1
                else:
                    vacias += 1

            if fichas_agente > 0 and fichas_rival > 0:
                continue
            if fichas_agente == 0 and fichas_rival == 0:
                continue

            if fichas_rival == 0:
                puntaje += pesos_eval['linea_factor'] * (fichas_agente ** pesos_eval['linea_exponente'])
                puntaje += vacias * pesos_eval['linea_vacia_bonus']
                if fichas_agente == self.k - 1 and vacias == 1:
                    amenazas_estructurales_agente += 1
            else:
                puntaje -= pesos_eval['linea_enemiga_factor'] * (fichas_rival ** pesos_eval['linea_exponente'])
                puntaje -= vacias * pesos_eval['linea_vacia_penal']
                if fichas_rival == self.k - 1 and vacias == 1:
                    amenazas_estructurales_rival += 1

        def contar_ganadas_en_uno(jugador):
            valor_victoria = 1 if jugador == 'X' else -1
            total = 0
            for movida in estado.movidas:
                tablero_tmp = tablero.copy()
                tablero_tmp[movida] = jugador
                if self.computa_utilidad(tablero_tmp, movida, jugador) == valor_victoria:
                    total += 1
            return total

        amenazas_agente = contar_ganadas_en_uno(jugador_agente)
        amenazas_rival = contar_ganadas_en_uno(rival)
        puntaje += pesos_eval['amenaza_propia'] * amenazas_agente
        puntaje -= pesos_eval['amenaza_rival'] * amenazas_rival

        if amenazas_estructurales_agente >= 2:
            puntaje += pesos_eval['doble_amenaza_propia'] * (amenazas_estructurales_agente - 1)
        if amenazas_estructurales_rival >= 2:
            puntaje -= pesos_eval['doble_amenaza_rival'] * (amenazas_estructurales_rival - 1)

        for celda in self.celdas_centro:
            if tablero.get(celda) == jugador_agente:
                puntaje += pesos_eval['centro']
            elif tablero.get(celda) == rival:
                puntaje -= pesos_eval['centro']

        for esquina in self.esquinas:
            if tablero.get(esquina) == jugador_agente:
                puntaje += pesos_eval['esquina']
            elif tablero.get(esquina) == rival:
                puntaje -= pesos_eval['esquina']

        if estado.jugador == jugador_agente:
            puntaje += pesos_eval['iniciativa']
        else:
            puntaje -= pesos_eval['iniciativa']

        return puntaje

    def contar_fichas(self, tablero, posicion, jugador, delta_xyz):
        (delta_x, delta_y, delta_z) = delta_xyz
        x, y, z = posicion
        longitud = 0
        while tablero.get((x, y, z)) == jugador:
            longitud += 1
            x, y, z = x + delta_x, y + delta_y, z + delta_z

        x, y, z = posicion

        while tablero.get((x, y, z)) == jugador:
            longitud += 1
            x, y, z = x - delta_x, y - delta_y, z - delta_z
        longitud -= 1
        return longitud

    def calcular_puntaje(self, longitud, jugador):
        if longitud >= self.k:
            return 100  # Jugada ganadora
        elif longitud == self.k - 1:
            return 10  # Secuencia crítica, a un paso de ganar
        elif longitud == self.k - 2:
            return 5  # Secuencia potencial
        elif longitud == 1:
            return 1  # Solo una ficha, valor menor
        return 0  # Sin valor relevante