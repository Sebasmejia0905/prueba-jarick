from estructuras import TablaHash, MinHeap, Trabajo


def id_valido(i):
    return type(i) is int and 1 <= i <= 1_000_000_000


def prioridad_valida(p):
    return type(p) is int and 1 <= p <= 5


def respuesta(trabajo):
    return None if trabajo is None else (trabajo.id, trabajo.prioridad)


class Motor:
    def __init__(self, cola=None):
        self.indice = TablaHash()
        # La cola alternativa solo se utiliza en las mediciones.
        self.cola = MinHeap() if cola is None else cola
        self.historial = []

    def registrar(self, identificador, prioridad):
        if not id_valido(identificador) or not prioridad_valida(prioridad):
            return False
        trabajo = Trabajo(identificador, prioridad)
        if not self.indice.insertar(identificador, trabajo):
            return False
        self.cola.agregar(trabajo)
        return True

    def consultar(self, identificador):
        if not id_valido(identificador):
            return None
        return respuesta(self.indice.obtener(identificador))

    def cambiar_prioridad(self, identificador, prioridad):
        if not id_valido(identificador) or not prioridad_valida(prioridad):
            return False
        trabajo = self.indice.obtener(identificador)
        if trabajo is None:
            return False
        trabajo.prioridad = prioridad
        self.cola.actualizar(trabajo)
        return True

    def cancelar(self, identificador):
        if not id_valido(identificador):
            return False
        trabajo = self.indice.eliminar(identificador)
        if trabajo is None:
            return False
        self.cola.quitar(trabajo)
        return True

    def ver_siguiente(self):
        return respuesta(self.cola.primero())

    def imprimir_siguiente(self):
        trabajo = self.cola.primero()
        if trabajo is None:
            return None
        resultado = respuesta(trabajo)
        self.cola.quitar(trabajo)
        self.indice.eliminar(trabajo.id)
        self.historial.append(resultado)
        return resultado

    def ver_historial(self):
        # Copia: modificar el resultado no modifica el motor.
        return self.historial.copy()
