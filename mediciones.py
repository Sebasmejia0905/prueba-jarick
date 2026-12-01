import csv
import random
import statistics
import time
from pathlib import Path

from motor import Motor
from motor_lento import MotorLento
from alternativas import ListaSinOrden

NOMBRES = ['registrar', 'consultar', 'cambiar_prioridad', 'cancelar',
           'ver_siguiente', 'imprimir_siguiente']
ESCENARIOS = {
    'S1_edicion': [35, 19, 10, 34, 1, 1],
    'S2_monitoreo': [10, 20, 5, 5, 55, 5],
}
TAMANOS = [20, 200, 2000, 20000]
REPETICIONES = 5
FOCO = ['registrar', 'ver_siguiente']
SALIDA = Path(__file__).resolve().parent / 'resultados'


def preparar(n, escenario, semilla):
    azar = random.Random(semilla)
    ids = list(range(1, n + 1))
    azar.shuffle(ids)
    inicial = []
    for i in ids:
        p = azar.choice([4, 4, 5, 5, 5, 1, 2, 3]) if escenario == 'S1_edicion' else azar.randint(1, 5)
        inicial.append((i, p))
    # El plan se prepara antes de cronometrar; la versión lenta determina
    # respuestas esperadas y permite seleccionar IDs realmente activos.
    referencia = MotorLento()
    referencia.pendientes = inicial.copy()
    activos = ids.copy()
    operaciones = []
    for nombre, porcentaje in zip(NOMBRES, ESCENARIOS[escenario]):
        operaciones.extend([nombre] * (2 * porcentaje))
    azar.shuffle(operaciones)
    siguiente_id = n + 1
    plan = []
    for nombre in operaciones:
        if nombre == 'registrar':
            args = (siguiente_id, azar.randint(1, 5))
            siguiente_id += 1
        elif nombre == 'cambiar_prioridad':
            args = (azar.choice(activos) if activos else 0, azar.randint(1, 5))
        elif nombre in ('consultar', 'cancelar'):
            args = (azar.choice(activos) if activos else 0,)
        else:
            args = ()
        esperado = getattr(referencia, nombre)(*args)
        if nombre == 'registrar' and esperado:
            activos.append(args[0])
        elif nombre == 'cancelar' and esperado:
            activos.remove(args[0])
        elif nombre == 'imprimir_siguiente' and esperado is not None:
            activos.remove(esperado[0])
        plan.append((nombre, args, esperado))
    return inicial, plan


def medir(inicial, plan, candidato):
    motor = Motor() if candidato == 'heap' else Motor(ListaSinOrden())
    for i, p in inicial:
        motor.registrar(i, p)
    tiempos = {nombre: [] for nombre in NOMBRES}
    # Solo se mide la llamada al método. La construcción, comparación de
    # respuestas, generación de datos y escritura de archivos quedan fuera.
    for nombre, args, esperado in plan:
        metodo = getattr(motor, nombre)
        inicio = time.perf_counter_ns()
        obtenido = metodo(*args)
        duracion = time.perf_counter_ns() - inicio
        if obtenido != esperado:
            raise AssertionError((candidato, nombre, args, obtenido, esperado))
        tiempos[nombre].append(duracion)
    return tiempos


def guardar_csv(nombre, filas):
    with (SALIDA / nombre).open('w', newline='', encoding='utf-8') as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)


def graficar(resumen):
    import matplotlib.pyplot as plt
    for operacion in FOCO:
        fig, ax = plt.subplots(figsize=(8, 4.8))
        for escenario in ESCENARIOS:
            for candidato in ('heap', 'lista'):
                filas = [f for f in resumen if f['operacion'] == operacion
                         and f['escenario'] == escenario and f['candidato'] == candidato]
                ax.plot([f['n'] for f in filas], [f['mediana_us_por_operacion'] for f in filas],
                        marker='o', linestyle='-' if candidato == 'heap' else '--',
                        label=f'{escenario} / {candidato}')
        ax.set_xscale('log')
        ax.set_yscale('log')
        ax.set_xticks(TAMANOS, labels=[str(n) for n in TAMANOS])
        ax.set_xlabel('Trabajos pendientes iniciales (n)')
        ax.set_ylabel('Mediana de medias por corrida (µs/operación)')
        ax.set_title(operacion + ': heap frente a lista sin ordenar')
        ax.grid(True, which='both', alpha=0.2)
        ax.legend(fontsize=8)
        fig.tight_layout()
        fig.savefig(SALIDA / (operacion + '.png'), dpi=160)
        plt.close(fig)


def main():
    SALIDA.mkdir(exist_ok=True)
    filas = []
    for escenario in ESCENARIOS:
        for n in TAMANOS:
            for repeticion in range(1, REPETICIONES + 1):
                semilla = 3002 + n + repeticion + (100000 if escenario == 'S2_monitoreo' else 0)
                inicial, plan = preparar(n, escenario, semilla)
                orden = ('heap', 'lista') if repeticion % 2 else ('lista', 'heap')
                for candidato in orden:
                    tiempos = medir(inicial, plan, candidato)
                    for nombre in NOMBRES + ['total']:
                        datos = tiempos[nombre] if nombre != 'total' else [t for lista in tiempos.values() for t in lista]
                        filas.append({'escenario': escenario, 'n': n, 'repeticion': repeticion,
                                      'semilla': semilla, 'candidato': candidato, 'operacion': nombre,
                                      'llamadas': len(datos), 'total_ns': sum(datos),
                                      'media_us_por_operacion': sum(datos) / len(datos) / 1000})
            print('Medido:', escenario, n, flush=True)
    guardar_csv('mediciones.csv', filas)
    resumen = []
    for escenario in ESCENARIOS:
        for n in TAMANOS:
            for candidato in ('heap', 'lista'):
                for nombre in NOMBRES + ['total']:
                    grupo = [f for f in filas if (f['escenario'], f['n'], f['candidato'], f['operacion']) ==
                             (escenario, n, candidato, nombre)]
                    resumen.append({'escenario': escenario, 'n': n, 'candidato': candidato,
                                    'operacion': nombre,
                                    'mediana_us_por_operacion': statistics.median(f['media_us_por_operacion'] for f in grupo),
                                    'mediana_total_ns': statistics.median(f['total_ns'] for f in grupo)})
    guardar_csv('resumen.csv', resumen)
    graficar(resumen)
    print('CSV y gráficos generados en', SALIDA)


if __name__ == '__main__':
    main()
