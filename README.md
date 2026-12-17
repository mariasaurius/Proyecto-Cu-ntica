# Vision y la búsqueda de la Gema de la Mente: el algoritmo de Grover

Proyecto de implementación — Introducción a la Computación Cuántica (3010809), UNAL sede Medellín.
Autora: María Paula Ardila Otero.

La Gema de la Mente está escondida en una de N = 2ⁿ bóvedas y Vision tiene un sensor (oráculo) que solo responde *sí* o *no*. Se compara una búsqueda clásica, que necesita del orden de N consultas, con el algoritmo de Grover, que necesita del orden de √N, en simulador ideal, simulador con ruido y hardware real de IBM Quantum.

## Estructura

| Archivo | Contenido |
|---|---|
| `codigo/sensor.py` | Función de búsqueda `f(w, x)` y sensor con contador de consultas |
| `codigo/clasico.py` | Búsqueda clásica `buscar_clasico(n, consultar)` |
| `codigo/oraculo.py` | Puerta `U_f` del sensor: `construir_oraculo(n, w)` |
| `codigo/grover.py` | Difusor, circuito de Grover, probabilidad teórica y `buscar(oraculo)` en simulador ideal |
| `codigo/iteraciones.py` | Probabilidad de éxito según el número de iteraciones: fórmula, circuito exacto y simulador |
| `codigo/comparacion.py` | Prueba reproducible: misma gema para ambos algoritmos y conteo de consultas |
| `codigo/hardware.py` | Experimento por rondas: estimación, ensayo con el ruido simulado de `ibm_kingston` (`FakeKingston`) y ejecución en IBM Quantum |
| `codigo/esperas.py` | Ensayo con ruido simulado que incluye las esperas de los qubits |
| `codigo/tiempos.py` | Tiempo de la búsqueda clásica, latencia por consulta y consultas esperadas de Grover |
| `codigo/contraste.py` | Contraste con un circuito de Bernstein-Vazirani: ensayo con el mismo ruido simulado y ejecución en IBM Quantum |
| `codigo/vision_grover.ipynb` | Notebook exploratorio inicial (borrador de octubre; el informe no usa sus resultados) |
| `resultados/` | Resultados que guarda el código (archivos `.json`) y el dibujo del circuito |
| `main.tex`, `Secciones/`, `Config/`, `Imágenes/` | Informe en LaTeX (sincronizado con Overleaf; compilar con XeLaTeX) |
| `diapositivas.tex` | Diapositivas de la sustentación (Beamer; compilar con XeLaTeX) |

## Cómo reproducir

Los resultados del informe se obtuvieron con Python 3.14 y las versiones anotadas en `requirements.txt`.

```bash
pip install -r requirements.txt
cd codigo
python clasico.py          # búsqueda clásica para todas las posiciones de la gema
python oraculo.py          # verifica U_f|x>|b> = |x>|b xor f(x)>
python grover.py           # Grover con n = 3 y dibujo del circuito
python iteraciones.py      # probabilidad de éxito para cada número de iteraciones
python comparacion.py      # prueba reproducible clásico vs. Grover (simulador ideal)
python hardware.py --estimar --ronda principal    # transpila y estima; no envía nada
python hardware.py --simulado --ronda principal   # simulador ideal y ruido simulado de ibm_kingston
python hardware.py --simulado --ronda piloto      # ensayo del piloto: n = 2 y 3, 1000 disparos
python esperas.py          # el mismo ensayo, con las esperas de los qubits
python tiempos.py          # tiempos clásicos y latencia por consulta
python contraste.py        # Grover frente a Bernstein-Vazirani con el mismo ruido simulado
```

Los programas usan semillas fijas (2026), así que sus resultados se repiten en cada ejecución. La excepción son los tiempos que mide `tiempos.py`, que dependen del computador y cambian un poco de una ejecución a otra. `contraste.py` lee los resultados que guarda `hardware.py --simulado --ronda principal`, por lo que se ejecuta después. `tiempos.py` toma la fracción de aciertos y la duración de los circuitos de la ejecución real (`resultados/hardware_principal.json`) y, si ese archivo no existe, del ensayo simulado.

## Hardware real

`hardware.py` y `contraste.py` solo envían trabajos a IBM Quantum con la opción `--enviar`, y nunca mientras `CRITERIO` valga `None`. Para ejecutar en el dispositivo se necesita una cuenta de IBM Quantum guardada una sola vez en el computador (`QiskitRuntimeService.save_account`); el token nunca va en el código ni en este repositorio.

```bash
python hardware.py --estimar --real --ronda principal   # estimación con la calibración del día
python hardware.py --enviar --ronda piloto              # piloto: n = 2 y 3, 1000 disparos
python hardware.py --enviar --ronda principal           # n = 2 a 6, 4000 disparos
python hardware.py --trabajo ID                         # recoger un trabajo ya enviado y su uso de QPU
python contraste.py --estimar --real                    # estimación del contraste con la calibración del día
python contraste.py --enviar                            # contraste: Bernstein-Vazirani, n = 2 a 6, 4000 disparos
python contraste.py --trabajo ID                        # recoger el trabajo del contraste
```

Los resultados del informe se obtuvieron en `ibm_kingston` el 17 de diciembre de 2026 y están en `resultados/hardware_piloto.json` (trabajo `dci0b09kg2os73eiqft0`) y `resultados/hardware_principal.json` (trabajo `dci0i2e3bgfs73dmr150`); el contraste con Bernstein-Vazirani se ejecutó el mismo día y está en `resultados/contraste_hardware.json` (trabajo `dci3ehe3bgfs73dmvoeg`). La opción `--enviar` no sobrescribe esos archivos: para repetir un trabajo hay que cambiarles antes el nombre.
