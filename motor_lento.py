from motor import id_valido, prioridad_valida


class MotorLento:
    def __init__(self):
        self.pendientes = []
        self.historial = []

    def _posicion(self, identificador):
        for i, (clave, _) in enumerate(self.pendientes):
            if clave == identificador:
                return i
        return -1

    def registrar(self, identificador, prioridad):
        if not id_valido(identificador) or not prioridad_valida(prioridad):
            return False
        if self._posicion(identificador) != -1:
            return False
        self.pendientes.append((identificador, prioridad))
        return True

    def consultar(self, identificador):
        if not id_valido(identificador):
            return None
        i = self._posicion(identificador)
        return None if i == -1 else self.pendientes[i]

    def cambiar_prioridad(self, identificador, prioridad):
        if not id_valido(identificador) or not prioridad_valida(prioridad):
            return False
        i = self._posicion(identificador)
        if i == -1:
            return False
        self.pendientes[i] = (identificador, prioridad)
        return True

    def cancelar(self, identificador):
        if not id_valido(identificador):
            return False
        i = self._posicion(identificador)
        if i == -1:
            return False
        self.pendientes.pop(i)
        return True

    def _mejor(self):
        if not self.pendientes:
            return -1
        mejor = 0
        for i in range(1, len(self.pendientes)):
            id1, p1 = self.pendientes[i]
            id2, p2 = self.pendientes[mejor]
            if p1 < p2 or (p1 == p2 and id1 < id2):
                mejor = i
        return mejor

    def ver_siguiente(self):
        i = self._mejor()
        return None if i == -1 else self.pendientes[i]

    def imprimir_siguiente(self):
        i = self._mejor()
        if i == -1:
            return None
        resultado = self.pendientes.pop(i)
        self.historial.append(resultado)
        return resultado

    def ver_historial(self):
        return self.historial.copy()
