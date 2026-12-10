# Vision y la búsqueda de la Gema de la Mente: el algoritmo de Grover

Proyecto de implementación — Introducción a la Computación Cuántica (3010809), UNAL sede Medellín.
Autora: María Paula Ardila Otero.

La Gema de la Mente está escondida en una de N = 2ⁿ bóvedas y Vision tiene un sensor (oráculo) que solo responde *sí* o *no*. Se compara una búsqueda clásica, que necesita del orden de N consultas, con el algoritmo de Grover, que necesita del orden de √N, en simulador ideal, simulador con ruido y hardware real de IBM Quantum.

## Estructura

El proyecto sigue la misma estructura del Taller 2 («La caja fuerte»), que el profesor indicó como modelo del proyecto.

| Archivo | Contenido | Equivale en el Taller 2 a |
|---|---|---|
| `codigo/sensor.py` | Función de búsqueda `f(w, x)` y sensor con contador de consultas | 1.2 y `crear_caja` del 1.3 |
| `codigo/clasico.py` | Búsqueda clásica `buscar_clasico(n, consultar)` | 1.3 |
| `codigo/oraculo.py` | Puerta `U_f` del sensor: `construir_oraculo(n, w)` | 2.1 |
| `codigo/grover.py` | Difusor, circuito de Grover y `buscar(oraculo)` en simulador ideal | 2.2 |
| `codigo/comparacion.py` | Prueba reproducible: misma gema para ambos y conteo de consultas | Entrega de la sección 2 |
| `codigo/hardware.py` | Ejecución en IBM Quantum (y ensayo con el ruido de `FakeMarrakesh`) | 3.1 a 3.3 |
| `codigo/vision_grover.ipynb` | Notebook exploratorio inicial (gráficas de iteraciones y ruido) | |
| `resultados/` | Figuras y resultados generados por el código | |
| `main.tex`, `Secciones/`, `Config/`, `Imágenes/` | Informe en LaTeX (sincronizado con Overleaf; compilar con XeLaTeX) | |

## Cómo reproducir

```bash
pip install -r requirements.txt
cd codigo
python clasico.py          # búsqueda clásica para todas las posiciones de la gema
python oraculo.py          # verifica U_f|x>|b> = |x>|b xor f(x)>
python grover.py           # Grover con n = 3 y dibujo del circuito
python comparacion.py      # prueba reproducible clásico vs. Grover
python hardware.py --estimar    # transpila y estima la duración sin enviar nada
python hardware.py --simulado   # ensayo con el ruido de ibm_marrakesh
python hardware.py              # hardware real (requiere cuenta de IBM Quantum y fijar CRITERIO)
```
