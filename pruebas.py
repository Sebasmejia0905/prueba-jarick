import random
import unittest
from estructuras import TablaHash
from motor import Motor
from motor_lento import MotorLento
from alternativas import ListaSinOrden


def verificar_invariantes(motor):
    tabla = motor.indice
    heap = motor.cola.datos
    claves = set()
    assert len(tabla.cubetas) >= 8
    assert tabla.cantidad * 4 <= len(tabla.cubetas) * 3
    for i, cubeta in enumerate(tabla.cubetas):
        for clave, trabajo in cubeta:
            assert clave % len(tabla.cubetas) == i
            assert clave not in claves and clave == trabajo.id
            claves.add(clave)
            assert 0 <= trabajo.posicion < len(heap)
            assert heap[trabajo.posicion] is trabajo
    assert len(claves) == tabla.cantidad == len(heap)
    for i, trabajo in enumerate(heap):
        assert trabajo.posicion == i
        assert trabajo.id in claves
        if i > 0:
            assert heap[(i - 1) // 2].clave() <= trabajo.clave()


class Pruebas(unittest.TestCase):
    def test_contratos(self):
        for motor in (Motor(), MotorLento(), Motor(ListaSinOrden())):
            self.assertIsNone(motor.ver_siguiente())
            self.assertIsNone(motor.imprimir_siguiente())
            self.assertIsNone(motor.consultar(99))
            self.assertFalse(motor.cancelar(99))
            self.assertFalse(motor.cambiar_prioridad(99, 2))
            self.assertEqual(motor.ver_historial(), [])
            for id_malo in (0, -1, 1_000_000_001, '1', True, 1.5):
                self.assertFalse(motor.registrar(id_malo, 1))
                self.assertIsNone(motor.consultar(id_malo))
                self.assertFalse(motor.cancelar(id_malo))
                self.assertFalse(motor.cambiar_prioridad(id_malo, 1))
            for p in (0, 6, None, '2', True, 2.5):
                self.assertFalse(motor.registrar(10, p))
            self.assertTrue(motor.registrar(1_000_000_000, 5))
            self.assertTrue(motor.cancelar(1_000_000_000))
            self.assertTrue(motor.registrar(10, 5))
            self.assertFalse(motor.registrar(10, 1))
            self.assertEqual(motor.consultar(10), (10, 5))
            for p in (0, 6, None, '2', True, 2.5):
                self.assertFalse(motor.cambiar_prioridad(10, p))
            self.assertEqual(motor.consultar(10), (10, 5))
            self.assertTrue(motor.registrar(8, 5))
            self.assertEqual(motor.ver_siguiente(), (8, 5))
            self.assertEqual(motor.ver_siguiente(), (8, 5))
            self.assertTrue(motor.cambiar_prioridad(10, 1))
            self.assertEqual(motor.ver_siguiente(), (10, 1))
            self.assertTrue(motor.cambiar_prioridad(10, 5))
            self.assertEqual(motor.ver_siguiente(), (8, 5))
            self.assertTrue(motor.cambiar_prioridad(8, 5))
            self.assertTrue(motor.cancelar(10))
            self.assertFalse(motor.cancelar(10))
            self.assertIsNone(motor.consultar(10))
            self.assertEqual(motor.imprimir_siguiente(), (8, 5))
            self.assertEqual(motor.ver_historial(), [(8, 5)])
            copia = motor.ver_historial()
            copia.clear()
            self.assertEqual(motor.ver_historial(), [(8, 5)])
            self.assertTrue(motor.registrar(8, 1))
            self.assertEqual(motor.imprimir_siguiente(), (8, 1))
            self.assertEqual(motor.ver_historial(), [(8, 5), (8, 1)])
            self.assertIsNone(motor.imprimir_siguiente())

    def test_colisiones_y_redimension(self):
        tabla = TablaHash()
        self.assertTrue(tabla.insertar(1, 'a'))
        self.assertTrue(tabla.insertar(9, 'b'))
        self.assertEqual(len(tabla.cubetas[1]), 2)
        self.assertFalse(tabla.insertar(9, 'c'))
        self.assertEqual(tabla.eliminar(1), 'a')
        self.assertEqual(tabla.obtener(9), 'b')
        self.assertIsNone(tabla.eliminar(1))
        for i in range(100, 180):
            self.assertTrue(tabla.insertar(i, i))
        self.assertGreater(len(tabla.cubetas), 8)
        for i in range(100, 180):
            self.assertEqual(tabla.obtener(i), i)
            self.assertEqual(tabla.eliminar(i), i)
        self.assertEqual(len(tabla.cubetas), 8)
        self.assertEqual(tabla.obtener(9), 'b')
        self.assertEqual(tabla.cantidad, 1)

    def test_heap_reparacion(self):
        motor = Motor()
        for i in range(30, 0, -1):
            motor.registrar(i, 3)
            verificar_invariantes(motor)
        self.assertTrue(motor.cambiar_prioridad(30, 1))
        self.assertEqual(motor.ver_siguiente(), (30, 1))
        verificar_invariantes(motor)
        self.assertTrue(motor.cambiar_prioridad(30, 5))
        verificar_invariantes(motor)
        for i in (15, 2, 30, 1):
            self.assertTrue(motor.cancelar(i))
            verificar_invariantes(motor)
        esperados = [(i, 3) for i in range(1, 31) if i not in (15, 2, 30, 1)]
        for esperado in esperados:
            self.assertEqual(motor.imprimir_siguiente(), esperado)
            verificar_invariantes(motor)
        self.assertIsNone(motor.ver_siguiente())

    def test_10000_operaciones(self):
        azar = random.Random(3002)
        motor, lento = Motor(), MotorLento()
        nombres = ['registrar', 'consultar', 'cambiar_prioridad', 'cancelar',
                   'ver_siguiente', 'imprimir_siguiente', 'ver_historial']
        pesos = [30, 20, 15, 10, 10, 10, 5]
        conteos = {nombre: 0 for nombre in nombres}
        consultas_ausentes = 0
        # Rango reducido: produce IDs repetidos y muchos inexistentes.
        for paso in range(10000):
            nombre = azar.choices(nombres, pesos)[0]
            i = azar.randint(0, 300)
            p = azar.randint(0, 6)
            if nombre in ('registrar', 'cambiar_prioridad'):
                args = (i, p)
            elif nombre in ('consultar', 'cancelar'):
                args = (i,)
            else:
                args = ()
            obtenido = getattr(motor, nombre)(*args)
            esperado = getattr(lento, nombre)(*args)
            self.assertEqual(obtenido, esperado, (paso, nombre, args))
            conteos[nombre] += 1
            if nombre == 'consultar' and obtenido is None:
                consultas_ausentes += 1
            verificar_invariantes(motor)
            self.assertEqual(sorted((t.id, t.prioridad) for t in motor.cola.datos),
                             sorted(lento.pendientes))
            self.assertEqual(motor.historial, lento.historial)
        self.assertGreater(consultas_ausentes, 0)
        print('\nOperaciones comparadas:', sum(conteos.values()))
        print('Distribución:', conteos)
        print('Consultas sin resultado:', consultas_ausentes)


if __name__ == '__main__':
    unittest.main(verbosity=2)
