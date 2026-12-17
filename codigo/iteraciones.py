"""Proyecto -- Vision y la Gema: probabilidad de éxito según el número de iteraciones.

Después de k iteraciones, la probabilidad de medir la gema es sin^2((2k+1) theta),
con sin(theta) = 1/sqrt(N). Para cada n se compara esa fórmula con el circuito de
k iteraciones de dos maneras: la probabilidad exacta, calculada con el vector de
estado, y la fracción de aciertos en el simulador ideal. El primer máximo queda
cerca de k = (pi/4) sqrt(N); con más iteraciones la probabilidad baja y después
sigue oscilando. Los números se guardan en resultados/iteraciones.json.
"""

import json
import math
from pathlib import Path
from qiskit import transpile
from qiskit_aer import AerSimulator
from oraculo import construir_oraculo
from grover import circuito_grover, distribucion_ideal, probabilidad_teorica, iteraciones_optimas
from hardware import gema

DISPAROS = 4000                            # disparos del simulador por cada valor de k
SEMILLA = 2026                             # semilla del simulador
RESULTADOS = Path(__file__).resolve().parent.parent / "resultados"


def frecuencia_simulada(oraculo, k, objetivo):
    """Fracción de los disparos del simulador ideal que miden la gema con k iteraciones.

    Es la misma ejecución de grover.buscar, pero con el número de iteraciones que
    se indique. La semilla es fija y es la misma para todos los k: los conteos se
    repiten cada vez que se ejecuta el programa.
    """
    qc = circuito_grover(oraculo, k)
    simulador = AerSimulator()
    trabajo = simulador.run(transpile(qc, simulador), shots=DISPAROS, seed_simulator=SEMILLA)
    return trabajo.result().get_counts().get(objetivo, 0) / DISPAROS


def calcular(n):
    """Fórmula, circuito y simulador para k = 0, 1, ..., 3 k_optimo + 2, con n qubits de bóveda."""
    N = 2**n
    w = gema(n)                                         # la misma bóveda del experimento en hardware
    objetivo = format(w, f"0{n}b")                      # w como cadena de bits, como la reporta Qiskit
    oraculo = construir_oraculo(n, w)
    k_optimo = iteraciones_optimas(n)
    k_maximo = 3 * k_optimo + 2                         # cubre más de una oscilación completa
    filas = []
    for k in range(k_maximo + 1):
        p_formula = probabilidad_teorica(n, k)
        p_circuito = distribucion_ideal(oraculo, k)[objetivo]   # exacta, sin disparos
        assert abs(p_formula - p_circuito) < 1e-9, f"n = {n}, k = {k}: la fórmula y el circuito no coinciden"
        filas.append({"k": k, "p_formula": p_formula, "p_circuito": p_circuito,
                      "frecuencia": frecuencia_simulada(oraculo, k, objetivo)})
    return {"n": n, "N": N, "w": w, "theta": math.asin(1 / math.sqrt(N)), "k_optimo": k_optimo, "filas": filas}


def imprimir(datos):
    """Tabla de un tamaño n; se marca el número de iteraciones que usa el proyecto."""
    n, N, k_optimo = datos["n"], datos["N"], datos["k_optimo"]
    print(f"\nn = {n}, N = {N}, w = {format(datos['w'], f'0{n}b')}, theta = {datos['theta']:.4f} rad")
    print(f"{'k':>4} {'fórmula':>9} {'circuito':>9} {'frecuencia':>11}")
    for fila in datos["filas"]:
        marca = "  <- k óptimo" if fila["k"] == k_optimo else ""
        print(f"{fila['k']:>4} {fila['p_formula']:>9.5f} {fila['p_circuito']:>9.5f} "
              f"{fila['frecuencia']:>11.5f}{marca}")
    print(f"(pi/4) sqrt(N) = {math.pi / 4 * math.sqrt(N):.4f}, k óptimo = {k_optimo}, "
          f"probabilidad con el k óptimo = {probabilidad_teorica(n, k_optimo):.5f}")


if __name__ == "__main__":
    tamanos = []
    for n in range(2, 7):
        datos = calcular(n)
        imprimir(datos)
        tamanos.append(datos)
    diferencia = max(abs(fila["p_formula"] - fila["p_circuito"]) for datos in tamanos for fila in datos["filas"])
    print(f"\ndiferencia máxima entre la fórmula y el circuito: {diferencia:.1e}")
    with open(RESULTADOS / "iteraciones.json", "w") as archivo:
        json.dump({"semilla": SEMILLA, "disparos": DISPAROS, "tamanos": tamanos}, archivo, indent=2)
    print("resultados guardados en resultados/iteraciones.json")
