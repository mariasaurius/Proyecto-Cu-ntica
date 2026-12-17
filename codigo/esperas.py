"""Proyecto -- Vision y la Gema: ensayo con ruido simulado que incluye las esperas de los qubits.

En el ensayo de hardware.py el modelo de ruido solo actúa cuando se aplica una puerta o
una medición. En el dispositivo, además, cada qubit pierde parte de su estado mientras
espera a que terminen las puertas de los demás. Aquí cada circuito transpilado se programa
en el tiempo: cada espera queda escrita como una instrucción delay, y el simulador le aplica
la pérdida que corresponde a los tiempos T1 y T2 del qubit que espera. Los circuitos, los
disparos y la semilla son los mismos de la ronda principal de hardware.py.

Uso:
    python esperas.py

No usa la cuenta de IBM Quantum ni envía nada: todo corre en este computador. Si ya existe
resultados/hardware_principal.json, las tablas incluyen los resultados del dispositivo real.
"""

import json
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_ibm_runtime import SamplerV2
from grover import circuito_grover
from hardware import RESULTADOS, RONDAS, SEMILLA, SIMULADOR, gema, intervalo_95, porcentaje
from oraculo import construir_oraculo


def fraccion_en_espera(qc_t, backend):
    """Fracción del tiempo que los qubits del circuito pasan esperando, entre el inicio y la medición."""
    ocupados = set()                                         # qubits físicos con alguna puerta o medición
    for inst in qc_t.data:
        if inst.operation.name not in ("delay", "barrier"):
            ocupados.update(qc_t.find_bit(q).index for q in inst.qubits)
    espera = sum(inst.operation.duration * backend.dt        # las esperas vienen en pasos de reloj (dt)
                 for inst in qc_t.data
                 if inst.operation.name == "delay" and qc_t.find_bit(inst.qubits[0]).index in ocupados)
    return espera / (len(ocupados) * qc_t.estimate_duration(backend.target, unit="s"))


def contraria(bits):
    """Bóveda con todos los bits contrarios a los de la cadena dada: 0101 -> 1010."""
    return "".join("1" if bit == "0" else "0" for bit in bits)


def ensayar(backend, con_esperas):
    """Ejecuta la ronda principal con el ruido simulado del dispositivo; devuelve una fila por tamaño."""
    pm = generate_preset_pass_manager(optimization_level=3, backend=backend, seed_transpiler=SEMILLA,
                                      # "alap": cada puerta se aplica lo más tarde posible y los huecos se llenan con delay
                                      scheduling_method="alap" if con_esperas else None)
    filas, entradas = [], []
    for n, disparos in RONDAS["principal"].items():
        qc_t = pm.run(circuito_grover(construir_oraculo(n, gema(n))))
        entradas.append((qc_t, None, disparos))
        filas.append({"n": n, "bits": format(gema(n), f"0{n}b"), "disparos": disparos,
                      "cz": qc_t.count_ops().get("cz", 0),
                      "fraccion_en_espera": fraccion_en_espera(qc_t, backend) if con_esperas else None})
    opciones = {"simulator": {"seed_simulator": SEMILLA}}    # semilla fija: los conteos se repiten en cada ejecución
    resultado = SamplerV2(mode=backend, options=opciones).run(entradas).result()
    for fila, r in zip(filas, resultado):
        conteos = r.data.c.get_counts()                      # c: registro clásico del circuito
        fila["aciertos"] = conteos.get(fila["bits"], 0)
        fila["contraria"] = conteos.get(contraria(fila["bits"]), 0)   # disparos que midieron la bóveda contraria
        fila["fraccion"] = fila["aciertos"] / fila["disparos"]
        fila["ic95"] = intervalo_95(fila["aciertos"], fila["disparos"])
    return filas


if __name__ == "__main__":
    backend = SIMULADOR()                                    # copia local del dispositivo, con su ruido
    sin_esperas = ensayar(backend, con_esperas=False)        # igual que hardware.py --simulado --ronda principal
    con_esperas = ensayar(backend, con_esperas=True)

    real = {}                                                # aciertos del dispositivo real, si ya se ejecutó
    ruta_real = RESULTADOS / "hardware_principal.json"
    if ruta_real.exists():
        with open(ruta_real, encoding="utf-8") as archivo:
            datos = json.load(archivo)
        if datos.get("estado") == "terminado":
            real = {fila["n"]: {"aciertos": fila["aciertos"], "fraccion": fila["fraccion"],
                                "contraria": fila["conteos"].get(contraria(fila["bits"]), 0)}
                    for fila in datos["tamanos"]}

    print(f"ruido simulado de {backend.name}, {RONDAS['principal'][2]} disparos por tamaño")
    print(f"{'n':>3} {'cz':>5} {'en espera':>10} {'sin esperas':>12} {'con esperas':>12} {'IC 95% (con esperas)':>21} "
          f"{'dispositivo':>12}")
    filas = []
    for s, c in zip(sin_esperas, con_esperas):
        n = s["n"]
        filas.append({"n": n, "bits": s["bits"], "disparos": s["disparos"], "cz": s["cz"],
                      "fraccion_en_espera": c["fraccion_en_espera"],
                      "sin_esperas": {campo: s[campo] for campo in ("aciertos", "fraccion", "ic95", "contraria")},
                      "con_esperas": {campo: c[campo] for campo in ("aciertos", "fraccion", "ic95", "contraria")},
                      "dispositivo": real.get(n)})
        intervalo = f"[{c['ic95'][0]:.1%}, {c['ic95'][1]:.1%}]"
        print(f"{n:>3} {s['cz']:>5} {c['fraccion_en_espera']:>10.0%} {porcentaje(s['fraccion']):>12} "
              f"{porcentaje(c['fraccion']):>12} {intervalo:>21} "
              f"{porcentaje(real[n]['fraccion']) if n in real else '-':>12}")

    print("\ndisparos que midieron la bóveda de la gema y la bóveda contraria (todos los bits cambiados)")
    print(f"{'n':>3} {'gema':>7} {'contraria':>10} | {'sin esperas':>12} {'con esperas':>12} {'dispositivo':>12}")
    for fila in filas:
        pares = [f"{origen['aciertos']} / {origen['contraria']}" if origen else "-"
                 for origen in (fila["sin_esperas"], fila["con_esperas"], fila["dispositivo"])]
        print(f"{fila['n']:>3} {fila['bits']:>7} {contraria(fila['bits']):>10} | {pares[0]:>12} {pares[1]:>12} {pares[2]:>12}")

    with open(RESULTADOS / "esperas.json", "w", encoding="utf-8") as archivo:
        json.dump({"dispositivo": backend.name, "semilla": SEMILLA, "tamanos": filas}, archivo, indent=2)
    print("\nresultados guardados en resultados/esperas.json")
