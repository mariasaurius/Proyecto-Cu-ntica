"""Proyecto -- Vision y la Gema: Grover en hardware cuántico de IBM.

Ejecuta el circuito de Grover para varios tamaños n en un mismo trabajo, con la
gema en la bóveda "alternada" (bits 1 en q_0, q_2, q_4, ...). El experimento se
hace por rondas: un piloto corto y una ronda principal. La fracción de aciertos
de cada tamaño se compara con el valor teórico, con el azar (1/N) y con el
criterio de éxito, y se acompaña de un intervalo de 95 % de confianza.

El dispositivo es ibm_kingston y su copia local, para estimar y ensayar, es FakeKingston.

Uso (R es piloto o principal; si se omite, piloto):
    python hardware.py --estimar [--ronda R]          # transpila para el simulador del dispositivo y estima (no usa la cuenta ni envía nada)
    python hardware.py --estimar --real [--ronda R]   # igual, con la calibración actual del dispositivo (no envía ni gasta QPU)
    python hardware.py --simulado [--ronda R]         # ensayo local: simulador ideal y ruido simulado del dispositivo
    python hardware.py --enviar [--ronda R]           # ejecución real en IBM Quantum (exige fijar antes CRITERIO)
    python hardware.py --trabajo ID                   # recoge un trabajo ya enviado: resultados, uso de QPU y tiempos

Los resultados quedan en resultados/hardware_<ronda>.json (hardware_<ronda>_simulado.json
en el ensayo local). La cuenta de IBM Quantum se guarda una sola vez en el computador
(el token no va en este archivo).
"""

import argparse
import json
import math
import statistics
from pathlib import Path
from qiskit.quantum_info import hellinger_fidelity
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
from qiskit_ibm_runtime.fake_provider import FakeKingston
from oraculo import construir_oraculo
from grover import buscar, circuito_grover, distribucion_ideal, iteraciones_optimas, probabilidad_teorica

# ---- Decisiones del experimento: se fijan ANTES de enviar el trabajo ----------
# El criterio se fijó antes de enviar el primer trabajo; su justificación está en la Sección 8
# del informe. Si CRITERIO vale None, el programa no envía nada al hardware real.
CRITERIO = 0.5                   # fracción mínima de aciertos para considerar satisfactoria la búsqueda
RONDAS = {"piloto": {2: 1000, 3: 1000},                                # ronda -> {n: disparos}; cada disparo es un intento
          "principal": {2: 4000, 3: 4000, 4: 4000, 5: 4000, 6: 4000}}  # (dentro de una ronda, los mismos disparos para todos)
DISPOSITIVO = "ibm_kingston"     # mismo dispositivo para todos los tamaños
SIMULADOR = FakeKingston         # copia local de ese dispositivo, con su ruido, para estimar y ensayar
SEMILLA = 2026                   # semilla del transpilador y de los simuladores
RESULTADOS = Path(__file__).resolve().parent.parent / "resultados"


def gema(n):
    """Bóveda con bits 1 en los qubits pares q_0, q_2, ...: 01, 101, 0101, 10101 y 010101 para n = 2, ..., 6."""
    return sum(1 << i for i in range(0, n, 2))


def probabilidad_sin_error(qc_t, target):
    """Probabilidad de que ninguna operación del circuito transpilado falle: producto de (1 - error) de cada una."""
    p = 1.0
    for inst in qc_t.data:
        nombre = inst.operation.name
        qubits = tuple(qc_t.find_bit(q).index for q in inst.qubits)              # qubits físicos donde actúa
        propiedades = target[nombre].get(qubits) if nombre in target else None   # las barreras no tienen calibración
        if propiedades is not None and propiedades.error is not None:
            p *= 1 - propiedades.error
    return p


def retardo_entre_disparos(backend):
    """Pausa del dispositivo entre un disparo y el siguiente, en segundos; imprime de dónde sale el valor."""
    retardo = getattr(backend, "default_rep_delay", None)   # está en la configuración del dispositivo
    origen = "valor por defecto del dispositivo"
    if retardo is None:
        retardo, origen = 250e-6, "supuesto: el dispositivo no lo informa"
    print(f"dispositivo: {backend.name};  retardo entre disparos: {retardo * 1e6:.0f} µs ({origen})")
    return retardo


def resumen_calibracion(backend):
    """Medianas de la calibración del dispositivo: error de cada operación y tiempos T1 y T2. Las imprime y las devuelve."""
    target = backend.target
    resumen, partes = {}, []
    for nombre in ("cz", "sx", "measure"):                  # puerta de dos qubits, puerta de un qubit y medición
        if nombre in target:
            errores = [p.error for p in target[nombre].values() if p is not None and p.error is not None]
            resumen[f"error_{nombre}"] = statistics.median(errores)
            partes.append(f"{nombre} {resumen[f'error_{nombre}']:.2%}")
    qubits = [q for q in (target.qubit_properties or []) if q is not None]
    t1 = [q.t1 for q in qubits if q.t1 is not None]         # tiempo que tarda un qubit en perder su energía
    t2 = [q.t2 for q in qubits if q.t2 is not None]         # tiempo que tarda en perder su fase
    if t1 and t2:
        resumen["t1_s"], resumen["t2_s"] = statistics.median(t1), statistics.median(t2)
        partes.append(f"T1 {resumen['t1_s'] * 1e6:.0f} µs, T2 {resumen['t2_s'] * 1e6:.0f} µs")
    print("calibración (medianas): error de " + ", ".join(partes))
    return resumen


def preparar(backend, ronda):
    """Transpila el circuito de cada tamaño de la ronda, estima lo que se espera e imprime la tabla.

    Devuelve las entradas del trabajo, una por tamaño, y los datos de la ronda que se guardan.
    """
    if len(set(RONDAS[ronda].values())) > 1:
        raise SystemExit("Todos los tamaños de una ronda deben llevar los mismos disparos: "
                         "SamplerV2 no acepta números de disparos distintos en un mismo trabajo.")
    retardo = retardo_entre_disparos(backend)
    calibracion = resumen_calibracion(backend)
    pm = generate_preset_pass_manager(optimization_level=3, backend=backend, seed_transpiler=SEMILLA)
    entradas, filas = [], []
    for n, disparos in RONDAS[ronda].items():
        w = gema(n)
        k = iteraciones_optimas(n)
        qc_t = pm.run(circuito_grover(construir_oraculo(n, w)))               # con las puertas y conexiones del dispositivo
        puertas = dict(qc_t.count_ops())
        p_teorica = probabilidad_teorica(n, k)
        p_sin_error = probabilidad_sin_error(qc_t, backend.target)
        entradas.append((qc_t, None, disparos))                               # (circuito, parámetros, disparos)
        filas.append({"n": n, "w": w, "bits": format(w, f"0{n}b"), "k": k, "disparos": disparos,
                      "puertas": puertas, "cz": puertas.get("cz", 0), "profundidad": qc_t.depth(),
                      "duracion_por_disparo_s": qc_t.estimate_duration(backend.target, unit="s"),
                      "qubits_fisicos": qc_t.layout.final_index_layout()[: n + 1],
                      "p_teorica": p_teorica, "p_sin_error": p_sin_error,
                      # modelo simple: si alguna operación falla, el resultado se supone al azar
                      "p_estimada": p_sin_error * p_teorica + (1 - p_sin_error) / 2**n})
    datos = {"dispositivo": backend.name, "ronda": ronda, "trabajo": None, "estado": None,
             "criterio": CRITERIO, "semilla": SEMILLA, "retardo_entre_disparos_s": retardo,
             "calibracion_medianas": calibracion,
             "uso_qpu_estimado_s": sum(fila["disparos"] * (fila["duracion_por_disparo_s"] + retardo) for fila in filas),
             "tamanos": filas}
    imprimir_estimacion(datos)
    return entradas, datos


def imprimir_estimacion(datos):
    """Tabla de lo que se espera de cada tamaño antes de ejecutar, y uso de QPU estimado."""
    filas = datos["tamanos"]
    print(f"{'n':>3} {'w':>7} {'k':>3} {'cz':>5} {'prof.':>6} {'dur. (µs)':>10} {'p sin error':>12} "
          f"{'p estimada':>11} {'disparos':>9} {'error est.':>11}")
    for fila in filas:
        error = math.sqrt(fila["p_estimada"] * (1 - fila["p_estimada"]) / fila["disparos"])   # error estándar esperado
        print(f"{fila['n']:>3} {fila['bits']:>7} {fila['k']:>3} {fila['cz']:>5} {fila['profundidad']:>6} "
              f"{fila['duracion_por_disparo_s'] * 1e6:>10.2f} {fila['p_sin_error']:>12.1%} "
              f"{fila['p_estimada']:>11.1%} {fila['disparos']:>9} {error:>11.2%}")
    disparos = sum(fila["disparos"] for fila in filas)
    circuito = sum(fila["disparos"] * fila["duracion_por_disparo_s"] for fila in filas)
    print(f"disparos totales: {disparos};  tiempo de circuito: {circuito:.4f} s")
    print(f"uso de QPU estimado: {datos['uso_qpu_estimado_s']:.2f} s  (suma de disparos x (duración por disparo "
          "+ retardo entre disparos); no incluye la preparación del trabajo)")


def intervalo_95(aciertos, disparos):
    """Intervalo aproximado de 95 % de confianza para la proporción de aciertos: [inferior, superior]."""
    fraccion = aciertos / disparos
    margen = 1.96 * math.sqrt(fraccion * (1 - fraccion) / disparos)
    if aciertos in (0, disparos):
        margen = 3 / disparos                                # regla del tres: con 0 aciertos (o todos) la fórmula da margen 0
    return [max(0.0, fraccion - margen), min(1.0, fraccion + margen)]


def porcentaje(fraccion):
    """Porcentaje con un decimal; el 1e-9 hace que una mitad exacta suba (2,25 % se imprime 2.3%), como en el informe."""
    return f"{100 * fraccion + 1e-9:.1f}%"


def analizar(fila, conteos, criterio):
    """Añade a la fila de un tamaño el análisis de sus conteos y lo imprime."""
    n, disparos = fila["n"], fila["disparos"]
    ideal = distribucion_ideal(construir_oraculo(n, fila["w"]), fila["k"])    # probabilidad exacta de cada bóveda, sin ruido
    fila["aciertos"] = conteos.get(fila["bits"], 0)                           # disparos que midieron la bóveda de la gema
    fila["fraccion"] = fila["aciertos"] / disparos
    fila["ic95"] = intervalo_95(fila["aciertos"], disparos)
    fila["azar"] = 1 / 2**n                                                   # acierto de quien elige una bóveda al azar
    fila["fidelidad_hellinger"] = hellinger_fidelity(ideal, conteos)          # 1 si las dos distribuciones coinciden
    fila["cumple_criterio"] = None if criterio is None else fila["fraccion"] >= criterio
    fila["conteos"] = conteos
    frecuentes = sorted(conteos.items(), key=lambda par: -par[1])[:4]         # los 4 resultados más medidos
    texto = ""
    if criterio is not None:
        texto = f", criterio {criterio:.0%} " + ("cumplido" if fila["cumple_criterio"] else "no cumplido")
    print(f"n = {n}: {fila['aciertos']}/{disparos} aciertos ({porcentaje(fila['fraccion'])}), "
          f"IC 95% [{fila['ic95'][0]:.1%}, {fila['ic95'][1]:.1%}], teórico {fila['p_teorica']:.1%}, "
          f"azar {porcentaje(fila['azar'])}, fidelidad {fila['fidelidad_hellinger']:.3f}{texto}")
    print("       más frecuentes:", ", ".join(f"{bits} ({veces})" for bits, veces in frecuentes))


def completar(datos, trabajo):
    """Espera el resultado del trabajo, analiza cada tamaño y marca la ronda como terminada."""
    resultado = trabajo.result()                             # en el hardware real, espera en la cola
    for fila, r in zip(datos["tamanos"], resultado):
        analizar(fila, r.data.c.get_counts(), datos["criterio"])   # c: registro clásico del circuito
    datos["estado"] = "terminado"


def consultar_uso(trabajo):
    """Imprime y devuelve el uso de QPU y las marcas de tiempo que IBM reporta para el trabajo."""
    uso = trabajo.usage()                                    # segundos de QPU descontados del presupuesto
    tiempos = trabajo.metrics().get("timestamps")            # creación, inicio y fin del trabajo
    print(f"uso de QPU: {uso} s  (si sale 0, IBM aún no lo ha calculado: repetir luego con --trabajo {trabajo.job_id()})")
    print("tiempos:", tiempos)
    return uso, tiempos


def guardar(datos, ruta):
    """Escribe los datos de la ronda en su archivo de resultados."""
    with open(ruta, "w") as archivo:
        json.dump(datos, archivo, indent=2)
    print(f"resultados guardados en resultados/{ruta.name}")


def ensayar(ronda):
    """Ensayo local de la ronda: simulador ideal y simulador con el ruido del dispositivo."""
    backend = SIMULADOR()                                    # copia local del dispositivo, con su ruido
    entradas, datos = preparar(backend, ronda)
    print("\nsimulador ideal (sin ruido):")
    for fila in datos["tamanos"]:                            # mismos disparos y misma semilla que con ruido
        _, conteos = buscar(construir_oraculo(fila["n"], fila["w"]), fila["disparos"], SEMILLA)
        fila["aciertos_ideal"] = conteos.get(fila["bits"], 0)
        print(f"n = {fila['n']}: {fila['aciertos_ideal']}/{fila['disparos']} aciertos, teórico {fila['p_teorica']:.1%}")
    print(f"\nsimulador con el ruido de {backend.name}:")
    opciones = {"simulator": {"seed_simulator": SEMILLA}}    # semilla fija: los conteos se repiten en cada ejecución
    trabajo = SamplerV2(mode=backend, options=opciones).run(entradas)
    completar(datos, trabajo)
    guardar(datos, RESULTADOS / f"hardware_{ronda}_simulado.json")


def enviar(ronda):
    """Envía la ronda al dispositivo real en un solo trabajo y espera su resultado."""
    ruta = RESULTADOS / f"hardware_{ronda}.json"
    if CRITERIO is None:
        raise SystemExit("CRITERIO es None: fija el criterio de éxito antes de enviar al hardware real "
                         "(para ensayar sin enviar: --estimar o --simulado).")
    if not 0 < CRITERIO < 1:
        raise SystemExit(f"CRITERIO = {CRITERIO}: debe ser una fracción entre 0 y 1 (para el 50 %, escribe 0.5).")
    if ruta.exists():
        raise SystemExit(f"Ya existe resultados/{ruta.name}: esa ronda ya se envió. Para recoger su trabajo usa "
                         "--trabajo ID; para repetirla, cambia antes el nombre de ese archivo.")
    backend = QiskitRuntimeService().backend(DISPOSITIVO)    # usa la cuenta guardada en el computador
    entradas, datos = preparar(backend, ronda)
    trabajo = SamplerV2(mode=backend).run(entradas)          # un solo trabajo con todos los tamaños
    datos["trabajo"], datos["estado"] = trabajo.job_id(), "enviado"
    print(f"\ntrabajo: {trabajo.job_id()}  (si el programa se interrumpe: python hardware.py --trabajo {trabajo.job_id()})")
    guardar(datos, ruta)                                     # antes de esperar en la cola, para no perder el trabajo
    print("esperando el resultado (puede tardar si hay cola)...")
    completar(datos, trabajo)
    datos["uso_qpu_s"], datos["tiempos"] = consultar_uso(trabajo)
    guardar(datos, ruta)


def archivo_del_trabajo(id_trabajo):
    """Busca en resultados/ el archivo cuyo campo "trabajo" es el id dado; devuelve (ruta, datos)."""
    for ruta in sorted(RESULTADOS.glob("hardware_*.json")):
        with open(ruta) as archivo:
            datos = json.load(archivo)
        if datos.get("trabajo") == id_trabajo:
            return ruta, datos
    return None, None


def recoger(id_trabajo):
    """Consulta un trabajo ya enviado; si terminó y su archivo sigue en "enviado", lo completa."""
    trabajo = QiskitRuntimeService().job(id_trabajo)
    estado = trabajo.status()                                # QUEUED, RUNNING, DONE, CANCELLED o ERROR
    print(f"trabajo: {id_trabajo}  estado: {estado}  dispositivo: {trabajo.backend().name}")
    uso, tiempos = consultar_uso(trabajo)
    ruta, datos = archivo_del_trabajo(id_trabajo)
    if datos is None:
        print("En resultados/ no hay un archivo con ese trabajo: no se guarda nada.")
        return
    datos["uso_qpu_s"], datos["tiempos"] = uso, tiempos
    if estado in ("CANCELLED", "ERROR"):
        datos["estado"] = "fallido"
        print("El trabajo terminó sin resultados.", trabajo.error_message() or "")
    elif estado != "DONE":
        print("El trabajo sigue en cola o ejecutándose: repite esta consulta más tarde.")
    elif datos["estado"] == "enviado":
        completar(datos, trabajo)                            # con el criterio que se guardó al enviar
    guardar(datos, ruta)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Grover en hardware de IBM: estimación, ensayo local y envío por rondas.")
    parser.add_argument("--ronda", choices=list(RONDAS), default="piloto", help="ronda del experimento (por defecto, piloto)")
    parser.add_argument("--real", action="store_true", help="con --estimar: usar la calibración actual del dispositivo real")
    grupo = parser.add_mutually_exclusive_group(required=True)   # sin una acción explícita no se hace nada
    grupo.add_argument("--estimar", action="store_true", help="solo transpilar y estimar; no envía nada")
    grupo.add_argument("--simulado", action="store_true", help="ensayo local: simulador ideal y ruido simulado del dispositivo")
    grupo.add_argument("--enviar", action="store_true", help="ejecución real en IBM Quantum (exige fijar antes CRITERIO)")
    grupo.add_argument("--trabajo", metavar="ID", help="recoger un trabajo ya enviado")
    argumentos = parser.parse_args()
    if argumentos.real and not argumentos.estimar:
        parser.error("--real solo se usa junto con --estimar")

    if argumentos.trabajo:
        recoger(argumentos.trabajo)
    elif argumentos.estimar:                                 # solo la tabla: no se envía ni se ejecuta nada
        backend = QiskitRuntimeService().backend(DISPOSITIVO) if argumentos.real else SIMULADOR()
        preparar(backend, argumentos.ronda)
    elif argumentos.simulado:
        ensayar(argumentos.ronda)
    else:                                                    # solo se llega aquí con --enviar
        enviar(argumentos.ronda)
