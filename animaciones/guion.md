# Guion de la sustentación (borrador)

Vision y la búsqueda de la Gema de la Mente. Duración máxima: 20 minutos. El guion suma 19, para tener un minuto de margen.

Este texto es una base: hay que leerlo en voz alta y cambiarlo hasta que suene natural. Lo que está entre «comillas» es lo que se dice; lo demás son indicaciones.

| Parte | Apoyo | Dura | Termina en |
|---|---|---|---|
| 1. La historia | `E01_Historia` | 1:00 | 1:00 |
| 2. Búsqueda clásica | `E02_Clasica` | 2:00 | 3:00 |
| 3. O(N) y O(√N) | `E03_Complejidad` | 1:15 | 4:15 |
| 4. El oráculo | `E04_Oraculo` | 1:00 | 5:15 |
| 5. De bóvedas a kets | `E05_Kets` | 1:15 | 6:30 |
| 6. Amplitudes y regla de Born | `E06_ReglaDeBorn` | 1:00 | 7:30 |
| 7. La compuerta U_f | `E07_PuertaUf` | 1:30 | 9:00 |
| 8. El signo menos | `E08_SignoMenos`, `E09_OraculoDeFase` | 1:45 | 10:45 |
| 9. El difusor | `E10_Difusor` | 1:30 | 12:15 |
| 10. El circuito | Tablet | 2:30 | 14:45 |
| 11. Cuántas iteraciones | Diapositiva «Cuántas iteraciones» | 0:45 | 15:30 |
| 12. El computador cuántico real | Diapositiva «Resultados en el dispositivo» | 2:00 | 17:30 |
| 13. Limitaciones y cierre | Diapositivas «Limitaciones» y «Conclusiones» | 1:30 | 19:00 |

---

## 1. La historia (1:00)

«Vision busca la Gema de la Mente. Está escondida en una de ocho bóvedas y por fuera todas son iguales. Lo único que tiene es un sensor: lo apunta a una bóveda y le responde sí o no. No le dice si está cerca ni hacia dónde seguir.»

«Eso es una búsqueda **no estructurada**: no hay ningún orden que ayude. Si las bóvedas estuvieran ordenadas, como en un directorio telefónico, se podría ir descartando la mitad cada vez. Aquí no.»

## 2. Búsqueda clásica (2:00)

«Sin pistas, solo queda revisar una por una.» *Dejar correr el video.*

«Si la gema está en la segunda, son dos consultas. Si está en la tercera, son tres. Si está en la octava son **siete**, no ocho, porque después de siete respuestas "no" ya se sabe dónde está.»

«¿Cuánto cuesta en promedio? Todas las posiciones son igual de probables, así que se promedian los ocho casos: 35 sobre 8, unas 4,4 consultas. Es más o menos la mitad de las bóvedas, **N medios**. En el peor caso son **N menos 1**.»

Aclarar si hace falta: aquí las bóvedas se numeran del 1 al 8 por el orden en que se revisan. Después se nombran con bits, de 000 a 111, y la cuenta empieza en 0.

## 3. O(N) y O(√N) (1:15)

«La mitad de N o N menos 1, en los dos casos, si se duplican las bóvedas se duplica el trabajo. Por eso la búsqueda exhaustiva es de orden **N**, una línea recta. Y no es que falte un método más astuto: sin pistas, ningún algoritmo clásico puede crecer más lento.»

«El algoritmo de Grover, de 1996, es de orden **raíz de N**. Con ocho bóvedas la diferencia es poca, 7 contra 2. Con un millón es enorme: un millón de consultas en el peor caso, contra unas 800.»

«La pregunta del resto de la charla es cómo se logra eso.»

## 4. El oráculo (1:00)

«Primero hay que escribir el sensor en matemáticas. Es una función *f*: entra una bóveda *x* y sale 1 si es la de la gema, que se llama *w*, y 0 si no.»

«A esto se le llama **oráculo**, y funciona como una caja negra: se le puede preguntar, pero no mirar por dentro. Por eso el costo se mide en **consultas**, en cuántas veces se le pregunta.»

## 5. De bóvedas a kets (1:15)

«Para un computador, cada bóveda es una cadena de bits. Con tres bits alcanzan justo ocho: la bóveda 5 es 101.»

«En el computador cuántico, cada bit se vuelve un qubit y la bóveda se escribe como un **ket**. Es una lista con una casilla por bóveda: un 1 en la casilla de la 101 y 0 en las demás.»

«Lo nuevo es que también se permiten **combinaciones** de todas las bóvedas. Cada casilla guarda entonces un número, un alfa, que se llama **amplitud**.»

## 6. Amplitudes y regla de Born (1:00)

«Una amplitud se parece a una probabilidad, pero puede ser **negativa**. Para obtener la probabilidad se eleva al cuadrado: esa es la **regla de Born**.»

«Al principio no se sabe nada, así que todas las bóvedas tienen la misma amplitud, 1 sobre raíz de 8. Al cuadrado da un octavo **para cada una**.»

Ojo: es Born, no Bohr.

## 7. La compuerta U_f (1:30)

«Para usar el sensor en un circuito hay que volverlo una compuerta, y toda compuerta cuántica se tiene que poder deshacer. Por eso la bóveda *x* sale igual y la respuesta se escribe en un qubit aparte, sumándole *f(x)*.»

«Es una suma de bits, así que 1 más 1 da 0. Sumar 1 es **voltear** el qubit. Entonces: si la bóveda es la de la gema, el qubit se voltea; si no, queda igual.»

«Cada uso de la compuerta es **una consulta**, aunque entren las ocho bóvedas a la vez. Pero eso no resuelve el problema: al medir sale una sola, al azar.»

El informe llama *b* a este qubit; en la animación es *y*.

## 8. El signo menos (1:45)

«El truco es preparar ese qubit en el estado **menos**, que es 0 menos 1. Si se voltea, queda 1 menos 0, que es lo mismo **con un signo menos adelante**.»

«Voltear un bit se convirtió en cambiar un signo. Como solo se voltea con la gema, solo la gema queda con el menos. Los dos casos se escriben en una sola fórmula: menos 1 elevado a *f(x)*.» *Pasar a `E09_OraculoDeFase`.*

«La gema quedó **marcada**: es la única con amplitud negativa. Pero si se midiera ahora no se notaría, porque al cuadrado el signo desaparece y sigue en un octavo. Falta convertir esa marca en probabilidad.»

## 9. El difusor (1:30)

«Eso lo hace el **difusor**, que refleja cada amplitud respecto al promedio: lo que estaba un poco por encima queda un poco por debajo, y lo que estaba muy por debajo queda muy por encima.»

«Siete bóvedas están apenas sobre el promedio y bajan un poco. La gema, por tener el signo menos, está muy por debajo y **salta**. Con una sola consulta pasa del 12,5 % al 78 %.»

«Marcar y reflejar es **una iteración**. Con la segunda se llega al 94,5 %. Y ahí hay que parar, porque otra iteración la bajaría al 33 %.»

## 10. El circuito, en la tablet (2:30)

```
            preparar        iteración (se repite 2 veces)     medir
q0  |0> ────── H ──────────┌──────┐────┌─────┐──────────────── M
q1  |0> ────── H ──────────│      │────│  D  │──────────────── M
q2  |0> ────── H ──────────│ U_f  │────└─────┘──────────────── M
q3  |0> ── X ─ H ──────────└──────┘────────────────────────────
               │                  │           │
         todas iguales      gema marcada   gema crece
```

Dibujarlo en este orden, una frase por trazo:

1. **Cuatro líneas.** «Tres qubits para la bóveda y uno para la respuesta. Todos empiezan en 0.»
2. **Una H en cada uno de los tres primeros.** «La compuerta Hadamard convierte el 0 en mitad 0 y mitad 1. Con tres qubits aparecen las ocho bóvedas con la misma amplitud.»
3. **X y luego H en el de abajo.** «Este queda en el estado menos, el que convierte el volteo en un signo.»
4. **La caja U_f, que toca las cuatro líneas.** «El oráculo marca la gema. Esta es la consulta.»
5. **La caja D, que toca solo las tres de arriba.** «El difusor convierte la marca en probabilidad. No toca la respuesta ni consulta el oráculo.»
6. **Una llave debajo de las dos cajas, con "× 2".** «Una iteración es esto, y con ocho bóvedas se repite dos veces: dos consultas.»
7. **Medición en los tres de arriba.** «Al medir sale 101 con probabilidad de 94,5 %.»

## 11. Cuántas iteraciones (0:45)

«¿Por qué raíz de N? La amplitud empieza en 1 sobre raíz de N, y cada iteración le suma más o menos 2 sobre raíz de N. Para acercarse a 1 hacen falta del orden de **raíz de N** pasos. La cuenta exacta es pi cuartos por raíz de N.»

«Esa es la ventaja: el clásico va sumando **probabilidades** y Grover va sumando **amplitudes**, que después se elevan al cuadrado.»

## 12. El computador cuántico real (2:00)

«Todo eso es en un computador perfecto. También se ejecutó en uno real, `ibm_kingston`, con 4000 repeticiones por tamaño. Antes de enviar se fijó un criterio: que al menos la mitad encontrara la gema.»

| n | Bóvedas | Teórico | Equipo real | Al azar | Compuertas de dos qubits |
|---|---|---|---|---|---|
| 2 | 4 | 100 % | 93,4 % | 25 % | 7 |
| 3 | 8 | 94,5 % | 61,2 % | 12,5 % | 54 |
| 4 | 16 | 96,1 % | 17,3 % | 6,3 % | 252 |
| 5 | 32 | 99,9 % | 5,7 % | 3,1 % | 733 |
| 6 | 64 | 99,7 % | 2,1 % | 1,6 % | 2090 |

«El criterio se cumple hasta ocho bóvedas. Con 64 ya casi da lo mismo que escoger al azar.»

«¿Por qué, si solo son seis consultas? Porque el ruido no depende de las consultas sino del **tamaño del circuito**. Cada compuerta de dos qubits falla un poco, y de 4 a 64 bóvedas se pasa de 7 a más de 2000.»

## 13. Limitaciones y cierre (1:30)

«Tres límites. El ruido crece con el circuito. La ventaja es en **consultas**, no en tiempo de reloj: para estos tamaños un computador normal es más rápido. Y para construir el oráculo en este experimento hubo que saber dónde estaba la gema, aunque el algoritmo nunca usa ese dato.»

«Entonces, ¿Vision encuentra la gema? En teoría, con raíz de N consultas en lugar de N. En el equipo real, por ahora, con ocho bóvedas sí y con sesenta y cuatro no. La ventaja es real; falta un computador que falle menos para aprovecharla.»

---

## Si falta tiempo

Quitar en este orden: `E09_OraculoDeFase` (la idea ya está en `E08`), la segunda mitad de `E06` y la tabla del final de `E03`.

## Preguntas probables

- **¿Cómo se construye el oráculo sin conocer w?** En una aplicación real se construye a partir de una condición que se puede comprobar, no de la respuesta. Comprobar si una solución sirve puede ser fácil aunque encontrarla sea difícil. En el experimento sí se usó w para armarlo.
- **Si entran todas las bóvedas a la vez, ¿por qué no basta una consulta?** Porque al medir sale una sola. Después de una consulta la gema está marcada, pero sigue en 1/8.
- **¿Grover tiene dos oráculos?** No para contar consultas. Algunos textos y videos llaman U_f0 a otra caja parecida que va dentro del difusor: marca el estado 000, que siempre es el mismo, y no sabe nada de la gema. Solo U_f consulta el sensor.
- **¿Qué pasa con más iteraciones?** El estado se pasa de largo. Con ocho bóvedas, la tercera iteración baja la probabilidad de 94,5 % a 33 %.
- **¿Grover acierta siempre?** No, acierta con probabilidad alta. Si se mide una bóveda equivocada, el sensor lo dice con una consulta más y se repite.
- **¿Se puede mejorar raíz de N?** No. Bennett, Bernstein, Brassard y Vazirani probaron en 1997 que ningún algoritmo cuántico lo hace con menos, en orden.
- **¿Por qué en el simulador con ruido salió mejor que en el equipo real?** El ensayo no contaba lo que pierden los qubits mientras esperan su turno. Al incluir esas esperas, el simulador también deja de cumplir el criterio con 16 bóvedas.
