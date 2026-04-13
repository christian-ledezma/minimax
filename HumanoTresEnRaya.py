import ast

from AgenteTresEnRaya import AgenteTresEnRaya


class HumanoTresEnRaya(AgenteTresEnRaya):
    def __init__(self, n=3):
        AgenteTresEnRaya.__init__(self, n)
        self.h = n
        self.v = n
        self.k = n

    def programa(self):
        print("Formato de jugada: (x, y, z)")
        while True:
            print("Jugadas permitidas: {}".format(self.jugadas(self.estado)))
            print("")
            cad_movida = input('jugada? ')
            try:
                movida = ast.literal_eval(cad_movida)
            except (ValueError, SyntaxError):
                print("Entrada invalida. Escribe algo como (1, 2, 3).")
                continue

            if not isinstance(movida, tuple) or len(movida) != 3:
                print("La jugada debe tener 3 coordenadas: (x, y, z).")
                continue

            if movida not in self.jugadas(self.estado):
                print("Esa casilla no esta disponible. Prueba otra.")
                continue

            self.set_acciones(movida)
            break
