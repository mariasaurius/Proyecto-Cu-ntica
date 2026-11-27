# Vision y la búsqueda de la Gema de la Mente: el algoritmo de Grover

Proyecto de implementación — Introducción a la Computación Cuántica (3010809), UNAL sede Medellín.
Autora: María Paula Ardila Otero.

La Gema de la Mente está escondida en una de N = 2ⁿ bóvedas y Vision tiene un sensor (oráculo) que solo responde *sí* o *no*. Se compara una búsqueda clásica, que necesita del orden de N consultas, con el algoritmo de Grover, que necesita del orden de √N, en simulador ideal, simulador con ruido y hardware real de IBM Quantum.

## Estructura

| Carpeta | Contenido |
|---|---|
| `codigo/` | Notebook con la búsqueda clásica y Grover en Qiskit |
| `resultados/` | Tablas y figuras generadas por el código |
| `main.tex`, `Secciones/`, `Config/`, `Imágenes/` | Informe en LaTeX (sincronizado con Overleaf; compilar con XeLaTeX) |

## Cómo reproducir

```bash
pip install -r requirements.txt
jupyter notebook codigo/vision_grover.ipynb
```

Para ejecutar en hardware real se necesita una cuenta de IBM Quantum Platform (ver la última sección del notebook).
