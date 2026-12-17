"""Proyecto -- Vision y la Gema: tiempos de la búsqueda clásica frente a un disparo de Grover.

Para cada tamaño n mide cuánto tarda una búsqueda clásica en Python, predice a partir
de qué latencia adicional d por consulta ese tiempo supera la duración de un disparo
del circuito de Grover (t_q) y comprueba la predicción poniendo la espera dentro de
consultar.

Uso:
    python tiempos.py                # medición completa
    python tiempos.py --rapido       # menos repeticiones, para ensayar
    python tiempos.py --datos RUTA   # otro archivo con los datos del experimento cuántico

No usa IBM Quantum: todo corre en este computador. La duración por disparo y los
aciertos de Grover se leen de los resultados que guarda hardware.py, y lo medido
aquí queda en resultados/tiempos.json.
"""

import argparse
import json
import math
import platform
import statistics
import time
from functools import partial
from pathlib import Path
from sensor import f, crear_sensor
from clasico import buscar_clasico

RESULTADOS = Path(__file__).resolve().parent.parent / "resultados"
ESPERAS = [1e-7, 1e-6, 1e-5, 1e-4, 1e-3]   # latencias d (s) que se ensayan con time.sleep
FACTORES = [0.25, 0.5, 1, 2, 4]            # múltiplos del umbral d* que se ensayan con espera activa


def leer_json(ruta):
    """Contenido de un archivo de resultados."""
    with open(ruta, encoding="utf-8") as archivo:
        return json.load(archivo)


def elegir_datos():
    """Archivo con los datos cuánticos: el de hardware real si ya terminó; si no, el simulado."""
    real = RESULTADOS / "hardware_principal.json"
    if real.exists() and leer_json(real).get("estado") == "terminado":
        return real
    return RESULTADOS / "hardware_principal_simulado.json"


def crear_sensor_con_espera(w, d):
    """Igual que crear_sensor, pero cada consulta duerme d segundos antes de responder."""
    contador = [0]

    def consultar(x):
        contador[0] += 1
        time.sleep(d)                         # latencia adicional de la consulta
        return f(w, x)

    return consultar, contador


def crear_sensor_con_espera_activa(w, d):
    """Igual que crear_sensor, pero cada consulta espera d segundos mirando el reloj.

    time.sleep no puede esperar microsegundos; este bucle sí, aunque mantiene ocupado
    el procesador y añade un costo propio a cada consulta, incluso con d = 0.
    """
    contador = [0]

    def consultar(x):
        contador[0] += 1
        fin = time.perf_counter() + d
        while time.perf_counter() < fin:      # espera activa: no avanza hasta que pasan d segundos
            pass
        return f(w, x)

    return consultar, contador


def buscar_y_contar(n, w):
    """Busca la gema escondida en w con un sensor nuevo: (bóveda encontrada, consultas usadas)."""
    consultar, contador = crear_sensor(n, w)
    return buscar_clasico(n, consultar), contador[0]


def tiempo_por_busqueda(n, sensores, repeticiones):
    """Tiempo medio de una búsqueda clásica, medido sobre una tanda de búsquedas seguidas.

    sensores es una lista de funciones consultar ya creadas: con una sola se mide una
    posición fija de la gema; con una por bóveda, el promedio sobre todas las posiciones.
    Se mide solo la llamada a buscar_clasico (las consultas, con su espera si la tienen,
    y el recorrido de las bóvedas) más el bucle que la repite. No se cuenta la creación
    del sensor, el arranque de Python ni la impresión de resultados.
    """
    pasadas = max(1, repeticiones // len(sensores))    # en cada pasada, una búsqueda por sensor
    inicio = time.perf_counter()
    for _ in range(pasadas):
        for consultar in sensores:
            buscar_clasico(n, consultar)
    return (time.perf_counter() - inicio) / (pasadas * len(sensores))


def minimos_por_rondas(mediciones, rondas):
    """Repite varias rondas una lista de mediciones y devuelve el menor tiempo de cada una.

    Cada medición es una función sin argumentos que devuelve un tiempo. En cada ronda se
    hacen todas, una tras otra, para que un rato lento del computador no caiga siempre
    sobre la misma. Los demás programas y los cambios de velocidad del procesador solo
    pueden alargar un tiempo, así que de cada medición se toma el mínimo de las rondas.
    """
    minimos = [math.inf] * len(mediciones)
    for _ in range(rondas):
        for i, medir in enumerate(mediciones):
            minimos[i] = min(minimos[i], medir())
    return minimos


def umbral_latencia(t_q, t_c, consultas):
    """Latencia d* por consulta a partir de la cual la búsqueda clásica tarda más que t_q.

    Con latencia d la búsqueda tarda t_c + consultas * d, que supera t_q cuando
    d > (t_q - t_c) / consultas. Si sin latencia ya tarda más (t_c >= t_q), d* = 0.
    """
    return max(0.0, (t_q - t_c) / consultas)


def umbral_con_aciertos(t_q, t_c, consultas, p):
    """Latencia por consulta a partir de la cual la búsqueda clásica tarda más que Grover repetido hasta acertar.

    Grover necesita en promedio 1/p disparos y, después de cada uno, una consulta clásica
    que comprueba la bóveda medida y que también espera d: tarda (t_q + d) / p. La búsqueda
    clásica tarda t_c + consultas * d, que es mayor cuando d > (t_q/p - t_c) / (consultas - 1/p).
    Si consultas <= 1/p, Grover hace más comprobaciones que consultas hace la búsqueda
    clásica y no hay umbral (None).
    """
    if p <= 0 or consultas <= 1 / p:
        return None
    return max(0.0, (t_q / p - t_c) / (consultas - 1 / p))


def ensayar_esperas(filas, crear, esperas, repeticiones, rondas):
    """Peor caso con una espera d dentro de consultar: tiempo por búsqueda y si supera t_q.

    crear es crear_sensor_con_espera o crear_sensor_con_espera_activa. esperas[n] es la
    lista de esperas que se ensayan con el tamaño n, y repeticiones[n], cuántas búsquedas
    se hacen en cada ronda. Devuelve los ensayos de cada tamaño: ensayos[n] es una lista.
    """
    casos = [(fila, d) for fila in filas for d in esperas[fila["n"]]]
    mediciones = []
    for fila, d in casos:
        consultar, _ = crear(fila["N"] - 1, d)        # gema en la última bóveda: N - 1 consultas
        mediciones.append(partial(tiempo_por_busqueda, fila["n"], [consultar], repeticiones[fila["n"]]))
    tiempos = minimos_por_rondas(mediciones, rondas)
    ensayos = {fila["n"]: [] for fila in filas}
    for (fila, d), t in zip(casos, tiempos):
        ensayos[fila["n"]].append({"d_s": d, "t_s": t, "cruza": t > fila["t_cuantico_s"]})
    return ensayos


def menor_cruce(ensayos, campo):
    """Primer valor ensayado (van de menor a mayor) con el que se supera t_q, o None."""
    for ensayo in ensayos:
        if ensayo["cruza"]:
            return ensayo[campo]
    return None


def celdas(ensayos, decimales):
    """Tiempos de los ensayos en µs, con * en los que superan t_q."""
    return " ".join(f"{e['t_s'] * 1e6:>11.{decimales}f}{'*' if e['cruza'] else ' '}" for e in ensayos)


def texto(valor, formato, escala=1):
    """El valor (multiplicado por la escala) con el formato dado, o "-" si no hay valor."""
    return "-" if valor is None else format(valor * escala, formato)


def contar_consultas(filas):
    """Sin latencia: consultas con la gema del experimento, en el peor caso y en promedio."""
    print("\nConsultas de la búsqueda clásica")
    print(f"{'n':>3} {'N':>4} {'w':>4} {'encuentra w':>12} {'consultas':>10} {'peor caso':>10} "
          f"{'promedio':>9} {'= (N-1)(N+2)/(2N)':>18}")
    for fila in filas:
        n, N, w = fila["n"], fila["N"], fila["w"]
        encontrada, consultas_w = buscar_y_contar(n, w)                   # misma gema del experimento cuántico
        consultas_peor = buscar_y_contar(n, N - 1)[1]                     # gema en la última bóveda del recorrido
        promedio = sum(buscar_y_contar(n, x)[1] for x in range(N)) / N    # una búsqueda por cada posición
        formula = (N - 1) * (N + 2) / (2 * N)
        fila.update(encuentra_gema=encontrada == w, consultas_misma_gema=consultas_w,
                    consultas_peor=consultas_peor, consultas_promedio=promedio,
                    consultas_promedio_formula=formula)
        print(f"{n:>3} {N:>4} {w:>4} {'sí' if encontrada == w else 'no':>12} {consultas_w:>10} "
              f"{consultas_peor:>10} {promedio:>9.3f} {'sí' if math.isclose(promedio, formula) else 'no':>18}")


def medir_sin_latencia(filas, consultas_ronda, rondas):
    """Sin latencia: tiempo por búsqueda (peor caso y promedio) y umbral de latencia predicho."""
    print("\nSin latencia: tiempo por búsqueda clásica t_c, duración de un disparo de Grover t_q")
    print("y umbral predicho d* = (t_q - t_c) / consultas (todo en µs)")
    print(f"{'n':>3} {'t_c peor':>10} {'t_c prom':>10} {'t_q':>10} {'d* peor':>10} {'d* prom':>10}")
    mediciones = []
    for fila in filas:
        n, N = fila["n"], fila["N"]
        peor = [crear_sensor(n, N - 1)[0]]                    # gema en la última bóveda del recorrido
        todas = [crear_sensor(n, w)[0] for w in range(N)]     # un sensor por cada posición de la gema
        mediciones.append(partial(tiempo_por_busqueda, n, peor, consultas_ronda // N))
        mediciones.append(partial(tiempo_por_busqueda, n, todas, consultas_ronda // N))
    tiempos = minimos_por_rondas(mediciones, rondas)
    for i, fila in enumerate(filas):
        n, t_q = fila["n"], fila["t_cuantico_s"]
        t_peor, t_prom = tiempos[2 * i], tiempos[2 * i + 1]   # en el mismo orden en que se añadieron
        d_peor = umbral_latencia(t_q, t_peor, fila["consultas_peor"])
        d_prom = umbral_latencia(t_q, t_prom, fila["consultas_promedio"])
        fila.update(t_clasico_peor_s=t_peor, t_clasico_promedio_s=t_prom,
                    d_umbral_peor_s=d_peor, d_umbral_promedio_s=d_prom)
        print(f"{n:>3} {t_peor * 1e6:>10.3f} {t_prom * 1e6:>10.3f} {t_q * 1e6:>10.3f} "
              f"{d_peor * 1e6:>10.3f} {d_prom * 1e6:>10.3f}")


def comprobar_con_sleep(filas, repeticiones):
    """Peor caso con time.sleep(d) dentro de consultar, para cada d de ESPERAS.

    Lleva pocas repeticiones y solo 3 rondas porque cada consulta duerme, como mínimo,
    alrededor de medio milisegundo.
    """
    ensayos = ensayar_esperas(filas, crear_sensor_con_espera, {fila["n"]: ESPERAS for fila in filas},
                              {fila["n"]: repeticiones for fila in filas}, 3)
    print("\nPeor caso con time.sleep(d) en cada consulta (d en s): tiempo por búsqueda en µs; * = supera t_q")
    print(f"{'n':>3} " + " ".join(f"{'d = ' + format(d, '.0e'):>12}" for d in ESPERAS) + f" {'menor d':>9}")
    for fila in filas:
        del_tamano = ensayos[fila["n"]]
        fila.update(ensayos_sleep=del_tamano, menor_espera_cruce_s=menor_cruce(del_tamano, "d_s"))
        print(f"{fila['n']:>3} {celdas(del_tamano, 1)} {texto(fila['menor_espera_cruce_s'], '.0e'):>9}")


def piso_sleep():
    """Duración real de time.sleep(1e-7) en este computador: mediana de 200 llamadas."""
    muestras = []
    for _ in range(200):
        inicio = time.perf_counter()
        time.sleep(1e-7)
        muestras.append(time.perf_counter() - inicio)
    return statistics.median(muestras)


def costo_espera_activa(n, repeticiones, rondas):
    """Costo propio c de la espera activa: lo que añade a cada consulta aunque d sea 0.

    Es el tiempo por consulta con espera activa de duración 0 menos el tiempo por
    consulta sin espera, medidos en el peor caso (N - 1 consultas por búsqueda).
    """
    N = 2**n
    sin_espera = [crear_sensor(n, N - 1)[0]]
    con_espera = [crear_sensor_con_espera_activa(N - 1, 0.0)[0]]
    t_sin, t_con = minimos_por_rondas([partial(tiempo_por_busqueda, n, sin_espera, repeticiones),
                                       partial(tiempo_por_busqueda, n, con_espera, repeticiones)], rondas)
    return max(0.0, (t_con - t_sin) / (N - 1))


def comprobar_con_espera_activa(filas, c, consultas_ronda, rondas):
    """Peor caso con espera activa d = factor x d*, para cada factor de FACTORES.

    Como la espera activa añade su costo c a cada consulta, el cruce se espera para
    d > d* - c. Si d* = 0 no hay nada que ensayar.
    """
    print("\nPeor caso con espera activa d = factor x d* en cada consulta (cruce esperado si d > d* - c)")
    print("d* y d* - c en µs; tiempo por búsqueda en µs; * = supera t_q")
    print(f"{'n':>3} {'d*':>8} {'d* - c':>8} " + " ".join(f"{'x ' + str(factor):>12}" for factor in FACTORES)
          + f" {'menor factor':>13}")
    esperas = {fila["n"]: [factor * fila["d_umbral_peor_s"] for factor in FACTORES]
               if fila["d_umbral_peor_s"] > 0 else [] for fila in filas}
    repeticiones = {fila["n"]: consultas_ronda // fila["N"] for fila in filas}
    todos = ensayar_esperas(filas, crear_sensor_con_espera_activa, esperas, repeticiones, rondas)
    for fila in filas:
        d_umbral, ensayos = fila["d_umbral_peor_s"], todos[fila["n"]]
        for factor, ensayo in zip(FACTORES, ensayos):
            ensayo["factor"] = factor
        fila.update(d_umbral_ajustado_s=max(0.0, d_umbral - c), ensayos_espera_activa=ensayos,
                    menor_factor_cruce=menor_cruce(ensayos, "factor"))
        linea = f"{fila['n']:>3} {d_umbral * 1e6:>8.3f} {fila['d_umbral_ajustado_s'] * 1e6:>8.3f} "
        if ensayos:
            print(linea + f"{celdas(ensayos, 2)} {texto(fila['menor_factor_cruce'], ''):>13}")
        else:
            print(linea + " se omite: sin latencia la búsqueda clásica ya tarda más que el disparo")


def grover_hasta_acertar(filas):
    """Para la discusión: Grover repetido hasta acertar, sin ruido y con la fracción de aciertos medida.

    El número de intentos hasta acertar es una variable geométrica de media 1/p, y cada
    intento usa k consultas cuánticas más una clásica para comprobar la bóveda medida.
    Sin ruido, p es la probabilidad teórica P_k; con ruido, p = aciertos / disparos.
    """
    print("\nGrover repetido hasta acertar: consultas esperadas (k+1)/p, sin ruido (P_k) y con p = aciertos / disparos")
    print(f"{'n':>3} {'k':>3} {'(k+1)/P_k':>10} {'p':>7} {'(k+1)/p':>9} {'clásico promedio':>17} {'clásico peor':>13}")
    for fila in filas:
        p = fila["aciertos_cuanticos"] / fila["disparos"]
        ideal = (fila["k"] + 1) / fila["p_teorica"]
        consultas = (fila["k"] + 1) / p if p > 0 else None
        fila.update(fraccion_aciertos=p, consultas_esperadas_ideal=ideal, consultas_esperadas_grover=consultas)
        print(f"{fila['n']:>3} {fila['k']:>3} {ideal:>10.2f} {p:>7.4f} {texto(consultas, '.2f'):>9} "
              f"{fila['consultas_promedio']:>17.2f} {fila['consultas_peor']:>13}")
    print("\nTiempo de circuito hasta acertar, t_q/p, y latencia por consulta a partir de la cual la búsqueda")
    print("clásica tarda más que Grover repetido hasta acertar, d > (t_q/p - t_c) / (consultas - 1/p)  (µs; - : no hay)")
    print(f"{'n':>3} {'1/p':>8} {'t_q/p':>10} {'umbral peor':>12} {'umbral prom':>12}")
    for fila in filas:
        p, t_q = fila["fraccion_aciertos"], fila["t_cuantico_s"]
        t_esperado = t_q / p if p > 0 else None
        d_peor = umbral_con_aciertos(t_q, fila["t_clasico_peor_s"], fila["consultas_peor"], p)
        d_prom = umbral_con_aciertos(t_q, fila["t_clasico_promedio_s"], fila["consultas_promedio"], p)
        fila.update(t_esperado_grover_s=t_esperado, d_umbral_aciertos_peor_s=d_peor, d_umbral_aciertos_promedio_s=d_prom)
        print(f"{fila['n']:>3} {texto(1 / p if p > 0 else None, '.2f'):>8} {texto(t_esperado, '.2f', 1e6):>10} "
              f"{texto(d_peor, '.2f', 1e6):>12} {texto(d_prom, '.2f', 1e6):>12}")


def main(argumentos):
    """Mide, predice los umbrales de latencia, los comprueba y guarda todo en resultados/tiempos.json."""
    rondas = 5 if argumentos.rapido else 40                    # de cada medición se toma el mínimo de las rondas
    consultas_ronda = 5000 if argumentos.rapido else 20000     # consultas clásicas por medición y ronda, aproximadamente
    ruta = Path(argumentos.datos) if argumentos.datos else elegir_datos()
    if not ruta.exists():
        raise SystemExit(f"No existe {ruta}: genera antes los datos con python hardware.py --simulado "
                         "--ronda principal, o indica otro archivo con --datos.")
    datos = leer_json(ruta)
    if any("aciertos" not in t for t in datos["tamanos"]):     # trabajo enviado que aún no tiene resultados
        raise SystemExit(f"{ruta} todavía no tiene los aciertos del experimento (estado: {datos.get('estado')}).")
    print(f"Python {platform.python_version()} en {platform.system()} {platform.release()} "
          f"({platform.processor() or platform.machine()})")
    print(f"Datos cuánticos: {ruta.name} (dispositivo: {datos['dispositivo']})")
    filas = [{"n": t["n"], "N": 2**t["n"], "w": t["w"], "k": t["k"], "p_teorica": t["p_teorica"],
              "t_cuantico_s": t["duracion_por_disparo_s"], "aciertos_cuanticos": t["aciertos"],
              "disparos": t["disparos"]} for t in datos["tamanos"]]

    contar_consultas(filas)
    medir_sin_latencia(filas, consultas_ronda, rondas)
    comprobar_con_sleep(filas, 2 if argumentos.rapido else 5)
    piso = piso_sleep()
    print(f"\ntime.sleep(1e-7) tarda en realidad {piso * 1e6:.1f} µs (mediana de 200 llamadas)")
    n_mayor = max(fila["n"] for fila in filas)
    c = costo_espera_activa(n_mayor, consultas_ronda // 2**n_mayor, rondas)
    resolucion = time.get_clock_info("perf_counter").resolution
    print(f"Costo propio de la espera activa: c = {c * 1e6:.3f} µs por consulta "
          f"(resolución del reloj: {resolucion * 1e6:.3f} µs)")
    comprobar_con_espera_activa(filas, c, consultas_ronda // 4, rondas)
    grover_hasta_acertar(filas)

    with open(RESULTADOS / "tiempos.json", "w", encoding="utf-8") as archivo:
        json.dump({"python": platform.python_version(), "sistema": platform.platform(),
                   "procesador": platform.processor(), "rapido": argumentos.rapido, "rondas": rondas,
                   "archivo_datos": ruta.name, "dispositivo": datos["dispositivo"],
                   "resolucion_reloj_s": resolucion, "piso_sleep_s": piso,
                   "costo_espera_activa_s": c, "tamanos": filas}, archivo, indent=2)
    print("\nresultados guardados en resultados/tiempos.json")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--rapido", action="store_true", help="menos repeticiones, para ensayar")
    parser.add_argument("--datos", help="archivo JSON con los datos del experimento cuántico")
    main(parser.parse_args())
