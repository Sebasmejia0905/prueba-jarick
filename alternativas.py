class ListaSinOrden:
    def __init__(self):
        self.datos = []

    def agregar(self, trabajo):
        trabajo.posicion = len(self.datos)
        self.datos.append(trabajo)

    def primero(self):
        if not self.datos:
            return None
        mejor = self.datos[0]
        for i in range(1, len(self.datos)):
            candidato = self.datos[i]
            if candidato.clave() < mejor.clave():
                mejor = candidato
        return mejor

    def actualizar(self, trabajo):
        # No existe un orden que reparar.
        pass

    def quitar(self, trabajo):
        # Intercambiar con el último evita desplazar toda la lista.
        i = trabajo.posicion
        ultimo = self.datos.pop()
        if i < len(self.datos):
            self.datos[i] = ultimo
            ultimo.posicion = i
        trabajo.posicion = -1
