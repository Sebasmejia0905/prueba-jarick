class TablaHash:
    def __init__(self):
        self.cubetas = [[] for _ in range(8)]
        self.cantidad = 0

    def _indice(self, clave):
        return clave % len(self.cubetas)

    def obtener(self, clave):
        for k, valor in self.cubetas[self._indice(clave)]:
            if k == clave:
                return valor
        return None

    def insertar(self, clave, valor):
        if self.obtener(clave) is not None:
            return False
        if (self.cantidad + 1) * 4 > len(self.cubetas) * 3:
            self._redimensionar(len(self.cubetas) * 2)
        self.cubetas[self._indice(clave)].append((clave, valor))
        self.cantidad += 1
        return True

    def eliminar(self, clave):
        cubeta = self.cubetas[self._indice(clave)]
        for i, (k, valor) in enumerate(cubeta):
            if k == clave:
                cubeta.pop(i)
                self.cantidad -= 1
                if len(self.cubetas) > 8 and self.cantidad * 4 < len(self.cubetas):
                    self._redimensionar(len(self.cubetas) // 2)
                return valor
        return None

    def _redimensionar(self, capacidad):
        anteriores = self.cubetas
        self.cubetas = [[] for _ in range(capacidad)]
        for cubeta in anteriores:
            for clave, valor in cubeta:
                self.cubetas[self._indice(clave)].append((clave, valor))


class Trabajo:
    def __init__(self, identificador, prioridad):
        self.id = identificador
        self.prioridad = prioridad
        self.posicion = -1

    def clave(self):
        # Menor prioridad numérica primero; empate por menor ID.
        return (self.prioridad, self.id)


class MinHeap:
    def __init__(self):
        self.datos = []

    def _intercambiar(self, i, j):
        self.datos[i], self.datos[j] = self.datos[j], self.datos[i]
        self.datos[i].posicion = i
        self.datos[j].posicion = j

    def _subir(self, i):
        while i > 0:
            padre = (i - 1) // 2
            if self.datos[padre].clave() <= self.datos[i].clave():
                break
            self._intercambiar(i, padre)
            i = padre

    def _bajar(self, i):
        n = len(self.datos)
        while 2 * i + 1 < n:
            menor = 2 * i + 1
            derecho = menor + 1
            if derecho < n and self.datos[derecho].clave() < self.datos[menor].clave():
                menor = derecho
            if self.datos[i].clave() <= self.datos[menor].clave():
                break
            self._intercambiar(i, menor)
            i = menor

    def agregar(self, trabajo):
        trabajo.posicion = len(self.datos)
        self.datos.append(trabajo)
        self._subir(trabajo.posicion)

    def primero(self):
        return self.datos[0] if self.datos else None

    def actualizar(self, trabajo):
        # La prioridad ya cambió. Solo una dirección puede ser necesaria.
        i = trabajo.posicion
        if i > 0 and trabajo.clave() < self.datos[(i - 1) // 2].clave():
            self._subir(i)
        else:
            self._bajar(i)

    def quitar(self, trabajo):
        i = trabajo.posicion
        ultimo = self.datos.pop()
        if i < len(self.datos):
            self.datos[i] = ultimo
            ultimo.posicion = i
            self.actualizar(ultimo)
        trabajo.posicion = -1
