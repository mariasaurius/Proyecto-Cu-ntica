"""Proyecto -- Vision y la Gema: contraste entre Grover y Bernstein-Vazirani.

Los dos algoritmos usan la consulta como una puerta, pero sus circuitos son muy
distintos después de transpilar. Bernstein-Vazirani encuentra una cadena secreta s
de n bits, con f(x) = s·x (mod 2), usando una sola consulta, y esa consulta solo
necesita una puerta de dos qubits por cada bit 1 de s. Aquí se transpila ese
circuito para el mismo dispositivo y con la misma cadena de bits de la gema, y se
ejecuta con los mismos disparos que la ronda principal de Grover: primero con el
ruido simulado del dispositivo y después en el dispositivo real, en un solo trabajo.
Lo que se espera del trabajo real (PREDICCION) se fija antes de enviarlo y se guarda con él.

Uso:
    python contraste.py                    # ensayo local con el ruido simulado (no usa la cuenta ni envía nada)
    python contraste.py --estimar          # transpila para el simulador del dispositivo y estima (no usa la cuenta ni envía nada)
    python contraste.py --estimar --real   # igual, con la calibración actual del dispositivo (no envía ni gasta QPU)
    python contraste.py --enviar           # ejecución real en IBM Quantum, con el CRITERIO de hardware.py
    python contraste.py --trabajo ID       # recoge el trabajo ya enviado: resultados, uso de QPU y tiempos

El ensayo local se compara con los datos de Grover que guardó hardware.py --simulado
--ronda principal y queda en resultados/contraste.json. La ejecución real se compara
con la ronda principal de Grover en el dispositivo (resultados/hardware_principal.json)
y queda en resultados/contraste_hardware.json.
"""

import argparse
import json
from qiskit import QuantumCircuit
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_aer import AerSimulator
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
from hardware import (CRITERIO, DISPOSITIVO, RESULTADOS, RONDAS, SEMILLA, SIMULADOR, consultar_uso, gema, guardar,
                      intervalo_95, porcentaje, probabilidad_sin_error, resumen_calibracion, retardo_entre_disparos)

RUTA = RESULTADOS / "contraste_hardware.json"                # resultados de la ejecución real
RUTA_GROVER = RESULTADOS / "hardware_principal.json"         # ronda principal de Grover en el mismo dispositivo
# Lo que se espera del trabajo real: se fija ANTES de enviarlo y se guarda junto con el criterio
PREDICCION = ("Bernstein-Vazirani cumple el criterio en todos los tamaños, "
              "también en los que Grover no lo cumplió")


def circuito_bv(n, s):
    """Circuito de Bernstein-Vazirani para la cadena s: una consulta y n + 1 qubits."""
    qc = QuantumCircuit(n + 1, n)
    qc.x(n)                                # respuesta: |0> -> |1>
    qc.h(range(n + 1))                     # entradas en superposición; respuesta en |->
    qc.barrier()
    for i in range(n):                     # la consulta: una CNOT por cada bit 1 de s
        if (s >> i) & 1:
            qc.cx(i, n)
    qc.barrier()
    qc.h(range(n))
    qc.measure(range(n), range(n))
    return qc


def ensayar():
    """Ensayo local: Bernstein-Vazirani y Grover con el mismo ruido simulado del dispositivo."""
    with open(RESULTADOS / "hardware_principal_simulado.json", encoding="utf-8") as archivo:
        grover = json.load(archivo)["tamanos"]             # datos de Grover con el mismo ruido simulado

    backend = SIMULADOR()                                  # copia local del dispositivo, con su ruido
    pm = generate_preset_pass_manager(optimization_level=3, backend=backend, seed_transpiler=SEMILLA)
    simulador = AerSimulator.from_backend(backend)

    print(f"{'n':>3} {'cadena':>7} | {'BV: consultas':>13} {'cz':>4} {'prof.':>6} {'aciertos':>10} | "
          f"{'Grover: consultas':>17} {'cz':>5} {'prof.':>6} {'aciertos':>10}")
    filas = []
    for g in grover:
        n, s, disparos = g["n"], g["w"], g["disparos"]     # la cadena secreta es la misma bóveda de la gema
        qc_t = pm.run(circuito_bv(n, s))
        conteos = simulador.run(qc_t, shots=disparos, seed_simulator=SEMILLA).result().get_counts()
        aciertos = conteos.get(g["bits"], 0)
        fila = {"n": n, "bits": g["bits"], "disparos": disparos,
                "bv": {"consultas": 1, "cz": qc_t.count_ops().get("cz", 0), "profundidad": qc_t.depth(),
                       "aciertos": aciertos, "fraccion": aciertos / disparos},
                "grover": {"consultas": g["k"], "cz": g["cz"], "profundidad": g["profundidad"],
                           "aciertos": g["aciertos"], "fraccion": g["fraccion"]}}
        filas.append(fila)
        bv, gr = fila["bv"], fila["grover"]
        print(f"{n:>3} {g['bits']:>7} | {bv['consultas']:>13} {bv['cz']:>4} {bv['profundidad']:>6} "
              f"{bv['aciertos']:>5}/{disparos} | {gr['consultas']:>17} {gr['cz']:>5} {gr['profundidad']:>6} "
              f"{gr['aciertos']:>5}/{disparos}")

    # Caso menos favorable para Bernstein-Vazirani: todos los bits de s en 1, es decir, n CNOT en la consulta
    print("\nBernstein-Vazirani con todos los bits de la cadena en 1:")
    todos_unos = []
    for g in grover:
        n, disparos = g["n"], g["disparos"]
        qc_t = pm.run(circuito_bv(n, 2**n - 1))
        conteos = simulador.run(qc_t, shots=disparos, seed_simulator=SEMILLA).result().get_counts()
        aciertos = conteos.get("1" * n, 0)
        todos_unos.append({"n": n, "bits": "1" * n, "disparos": disparos, "cz": qc_t.count_ops().get("cz", 0),
                           "profundidad": qc_t.depth(), "aciertos": aciertos, "fraccion": aciertos / disparos})
        print(f"{n:>3} {'1' * n:>7} | cz {todos_unos[-1]['cz']:>3}  prof. {todos_unos[-1]['profundidad']:>3}  "
              f"aciertos {aciertos:>5}/{disparos}")

    with open(RESULTADOS / "contraste.json", "w", encoding="utf-8") as archivo:
        json.dump({"dispositivo": backend.name, "semilla": SEMILLA, "tamanos": filas, "todos_unos": todos_unos},
                  archivo, indent=2)
    print("\nresultados guardados en resultados/contraste.json")


def preparar(backend):
    """Transpila el circuito de cada tamaño de la ronda principal, estima lo que se espera e imprime la tabla.

    Devuelve las entradas del trabajo, una por tamaño, y los datos que se guardan.
    """
    retardo = retardo_entre_disparos(backend)
    calibracion = resumen_calibracion(backend)
    pm = generate_preset_pass_manager(optimization_level=3, backend=backend, seed_transpiler=SEMILLA)
    entradas, filas = [], []
    for n, disparos in RONDAS["principal"].items():          # mismos tamaños y disparos que la ronda principal de Grover
        s = gema(n)                                          # la cadena secreta es la misma bóveda de la gema
        qc_t = pm.run(circuito_bv(n, s))                     # con las puertas y conexiones del dispositivo
        puertas = dict(qc_t.count_ops())
        p_sin_error = probabilidad_sin_error(qc_t, backend.target)
        entradas.append((qc_t, None, disparos))              # (circuito, parámetros, disparos)
        filas.append({"n": n, "s": s, "bits": format(s, f"0{n}b"), "consultas": 1, "disparos": disparos,
                      "puertas": puertas, "cz": puertas.get("cz", 0), "profundidad": qc_t.depth(),
                      "duracion_por_disparo_s": qc_t.estimate_duration(backend.target, unit="s"),
                      "qubits_fisicos": qc_t.layout.final_index_layout()[: n + 1],
                      "p_sin_error": p_sin_error,
                      # sin ruido el circuito mide s siempre; modelo simple: si alguna operación falla, el resultado se supone al azar
                      "p_estimada": p_sin_error + (1 - p_sin_error) / 2**n})
    datos = {"dispositivo": backend.name, "trabajo": None, "estado": None, "criterio": CRITERIO,
             "prediccion": PREDICCION, "semilla": SEMILLA,
             "retardo_entre_disparos_s": retardo, "calibracion_medianas": calibracion,
             "uso_qpu_estimado_s": sum(fila["disparos"] * (fila["duracion_por_disparo_s"] + retardo) for fila in filas),
             "tamanos": filas}
    print(f"{'n':>3} {'cadena':>7} {'cz':>4} {'prof.':>6} {'dur. (µs)':>10} {'p sin error':>12} {'p estimada':>11} {'disparos':>9}")
    for fila in filas:
        print(f"{fila['n']:>3} {fila['bits']:>7} {fila['cz']:>4} {fila['profundidad']:>6} "
              f"{fila['duracion_por_disparo_s'] * 1e6:>10.2f} {fila['p_sin_error']:>12.1%} "
              f"{fila['p_estimada']:>11.1%} {fila['disparos']:>9}")
    print(f"disparos totales: {sum(fila['disparos'] for fila in filas)};  uso de QPU estimado: "
          f"{datos['uso_qpu_estimado_s']:.2f} s  (no incluye la preparación del trabajo)")
    return entradas, datos


def leer_grover():
    """Lee la ronda principal de Grover en el dispositivo: devuelve su trabajo y sus datos por tamaño."""
    if not RUTA_GROVER.exists():
        raise SystemExit(f"Falta resultados/{RUTA_GROVER.name}: el contraste se compara con la ronda principal "
                         "de Grover en el dispositivo (python hardware.py --enviar --ronda principal).")
    with open(RUTA_GROVER, encoding="utf-8") as archivo:
        principal = json.load(archivo)
    if principal.get("estado") != "terminado":
        raise SystemExit(f"resultados/{RUTA_GROVER.name} no está terminado: recoge antes ese trabajo "
                         "(python hardware.py --trabajo ID).")
    return principal["trabajo"], {g["n"]: g for g in principal["tamanos"]}


def completar(datos, trabajo):
    """Espera el resultado del trabajo, cuenta los aciertos de cada tamaño y los pone junto a los de Grover."""
    datos["trabajo_grover"], grover = leer_grover()
    resultado = trabajo.result()                             # en el hardware real, espera en la cola
    for fila, r in zip(datos["tamanos"], resultado):
        n, disparos = fila["n"], fila["disparos"]
        conteos = r.data.c.get_counts()                      # c: registro clásico del circuito
        fila["aciertos"] = conteos.get(fila["bits"], 0)      # disparos que midieron la cadena secreta
        fila["fraccion"] = fila["aciertos"] / disparos
        fila["ic95"] = intervalo_95(fila["aciertos"], disparos)
        fila["azar"] = 1 / 2**n                              # acierto de quien elige una cadena al azar
        fila["cumple_criterio"] = fila["fraccion"] >= datos["criterio"]
        fila["conteos"] = conteos
        g = grover[n]                                        # el mismo tamaño en la ronda principal de Grover
        fila["grover"] = {"consultas": g["k"], "cz": g["cz"], "profundidad": g["profundidad"],
                          "aciertos": g["aciertos"], "fraccion": g["fraccion"], "ic95": g["ic95"]}
        print(f"n = {n}: {fila['aciertos']}/{disparos} aciertos ({porcentaje(fila['fraccion'])}), "
              f"IC 95% [{fila['ic95'][0]:.1%}, {fila['ic95'][1]:.1%}], azar {porcentaje(fila['azar'])}, "
              f"criterio {datos['criterio']:.0%} " + ("cumplido" if fila["cumple_criterio"] else "no cumplido")
              + f", cz {fila['cz']}  |  Grover: {g['aciertos']}/{g['disparos']} ({porcentaje(g['fraccion'])}), cz {g['cz']}")
    datos["prediccion_cumplida"] = all(fila["cumple_criterio"] for fila in datos["tamanos"])
    print(f"predicción ({datos['prediccion']}): " + ("cumplida" if datos["prediccion_cumplida"] else "no cumplida"))
    datos["estado"] = "terminado"


def enviar():
    """Envía el contraste al dispositivo real en un solo trabajo y espera su resultado."""
    if CRITERIO is None:
        raise SystemExit("CRITERIO es None: fija el criterio de éxito en hardware.py antes de enviar al hardware real.")
    if not 0 < CRITERIO < 1:
        raise SystemExit(f"CRITERIO = {CRITERIO}: debe ser una fracción entre 0 y 1 (para el 50 %, escribe 0.5).")
    if RUTA.exists():
        raise SystemExit(f"Ya existe resultados/{RUTA.name}: el contraste ya se envió. Para recoger su trabajo usa "
                         "--trabajo ID; para repetirlo, cambia antes el nombre de ese archivo.")
    leer_grover()                                            # sin la ronda principal de Grover no hay con qué comparar
    backend = QiskitRuntimeService().backend(DISPOSITIVO)    # usa la cuenta guardada en el computador
    entradas, datos = preparar(backend)
    trabajo = SamplerV2(mode=backend).run(entradas)          # un solo trabajo con todos los tamaños
    datos["trabajo"], datos["estado"] = trabajo.job_id(), "enviado"
    print(f"\ntrabajo: {trabajo.job_id()}  (si el programa se interrumpe: python contraste.py --trabajo {trabajo.job_id()})")
    guardar(datos, RUTA)                                     # antes de esperar en la cola, para no perder el trabajo
    print("esperando el resultado (puede tardar si hay cola)...")
    completar(datos, trabajo)
    guardar(datos, RUTA)                                     # los aciertos quedan guardados aunque falle la consulta del uso
    datos["uso_qpu_s"], datos["tiempos"] = consultar_uso(trabajo)
    guardar(datos, RUTA)


def recoger(id_trabajo):
    """Consulta el trabajo ya enviado; si terminó y su archivo sigue en "enviado", lo completa."""
    datos = None
    if RUTA.exists():
        with open(RUTA, encoding="utf-8") as archivo:
            datos = json.load(archivo)
    if datos is None or datos.get("trabajo") != id_trabajo:
        raise SystemExit(f"resultados/{RUTA.name} no existe o no corresponde a ese trabajo: no se consulta ni se guarda nada.")
    trabajo = QiskitRuntimeService().job(id_trabajo)
    estado = trabajo.status()                                # QUEUED, RUNNING, DONE, CANCELLED o ERROR
    print(f"trabajo: {id_trabajo}  estado: {estado}  dispositivo: {trabajo.backend().name}")
    datos["uso_qpu_s"], datos["tiempos"] = consultar_uso(trabajo)
    if estado in ("CANCELLED", "ERROR"):
        datos["estado"] = "fallido"
        print("El trabajo terminó sin resultados.", trabajo.error_message() or "")
    elif estado != "DONE":
        print("El trabajo sigue en cola o ejecutándose: repite esta consulta más tarde.")
    elif datos["estado"] == "enviado":
        completar(datos, trabajo)                            # con el criterio que se guardó al enviar
    guardar(datos, RUTA)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Contraste entre Grover y Bernstein-Vazirani: ensayo local, estimación y envío.")
    parser.add_argument("--real", action="store_true", help="con --estimar: usar la calibración actual del dispositivo real")
    grupo = parser.add_mutually_exclusive_group()            # sin opciones: ensayo local, que no envía nada
    grupo.add_argument("--estimar", action="store_true", help="solo transpilar y estimar; no envía nada")
    grupo.add_argument("--enviar", action="store_true", help="ejecución real en IBM Quantum (exige que CRITERIO esté fijado)")
    grupo.add_argument("--trabajo", metavar="ID", help="recoger el trabajo ya enviado")
    argumentos = parser.parse_args()
    if argumentos.real and not argumentos.estimar:
        parser.error("--real solo se usa junto con --estimar")

    if argumentos.trabajo:
        recoger(argumentos.trabajo)
    elif argumentos.estimar:                                 # solo la tabla: no se envía ni se ejecuta nada
        preparar(QiskitRuntimeService().backend(DISPOSITIVO) if argumentos.real else SIMULADOR())
    elif argumentos.enviar:
        enviar()
    else:
        ensayar()
