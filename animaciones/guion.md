# Guion de la sustentación (borrador)

Vision y la búsqueda de la Gema de la Mente. Duración máxima: 20 minutos. El guion suma 19:45: queda justo, así que conviene tener claro qué quitar (está al final).

Este texto es una base: hay que leerlo en voz alta y cambiarlo hasta que suene natural. Lo que está entre «comillas» es lo que se dice; lo demás son indicaciones.

| Parte | Apoyo | Dura | Termina en |
|---|---|---|---|
| 1. La historia y el problema | `E01_Historia` | 1:30 | 1:30 |
| 2. Búsqueda clásica | `E02_Clasica` | 1:45 | 3:15 |
| 3. O(N) y O(√N) | `E03_Complejidad` | 1:00 | 4:15 |
| 4. El oráculo | `E04_Oraculo` | 0:45 | 5:00 |
| 5. El circuito completo | `E05_Circuito` (o la tablet) | 1:15 | 6:15 |
| 6. Superposición: de bóvedas a kets | `E06_Kets` | 1:00 | 7:15 |
| 7. Amplitudes y regla de Born | `E07_ReglaDeBorn` | 1:00 | 8:15 |
| 8. La compuerta U_f | `E08_PuertaUf` | 1:30 | 9:45 |
| 9. El signo menos | `E09_SignoMenos` (`E10_OraculoDeFase` es opcional) | 1:00 | 10:45 |
| 10. El difusor | `E11_Difusor` | 1:00 | 11:45 |
| 11. El promedio, con 4 bóvedas | `E12_Promedio` | 1:00 | 12:45 |
| 12. El estado como una flecha | `E13_Plano` | 1:15 | 14:00 |
| 13. Dos reflexiones | `E14_Reflexiones` | 2:00 | 16:00 |
| 14. Cuántas iteraciones | Diapositivas «Geometría: cada iteración es un giro» y «Cuántas iteraciones» | 0:45 | 16:45 |
| 15. El computador cuántico real | Diapositiva «Resultados en el dispositivo» | 1:45 | 18:30 |
| 16. Limitaciones y cierre | Diapositivas «Limitaciones» y «Conclusiones» | 1:15 | 19:45 |

El hilo: primero el problema y lo mejor que se puede hacer sin computador cuántico (partes 1 a 4); luego el circuito completo como mapa (parte 5); luego cada pieza del mapa (partes 6 a 13); y al final cuántas veces se repite y qué pasó en el equipo real.

---

## 1. La historia y el problema (1:30)

«Vision busca la Gema de la Mente. Está escondida en una de ocho bóvedas y por fuera todas son iguales. Lo único que tiene es un sensor: lo apunta a una bóveda y le responde sí o no. No le dice si está cerca ni hacia dónde seguir.»

*Cuando aparece la definición:*

«Escrito formalmente: hay una colección de N elementos sin ningún orden que ayude. Hay una función *f* que recibe una cadena de *n* bits, que aquí es la etiqueta de una bóveda, y responde 1 o 0. El objetivo es encontrar la *x* para la que *f* responde 1.»

«Se llama búsqueda **no estructurada** porque *f* es arbitraria: no promete ningún patrón que haga fácil encontrar la solución. Si las bóvedas estuvieran ordenadas, como un directorio telefónico, se podría descartar la mitad cada vez. Aquí lo único que se puede hacer es preguntar.»

## 2. Búsqueda clásica (1:45)

«Sin pistas, solo queda revisar una por una.» *Dejar correr el video.*

«Si la gema está en la segunda, son dos consultas. Si está en la tercera, son tres. Si está en la octava son **siete**, no ocho, porque después de siete respuestas "no" ya se sabe dónde está.»

«¿Cuánto cuesta en promedio? Todas las posiciones son igual de probables, así que se promedian los ocho casos: 35 sobre 8, unas 4,4 consultas. Es más o menos la mitad de las bóvedas, **N medios**. En el peor caso son **N menos 1**.»

Aclarar si hace falta: aquí las bóvedas se numeran del 1 al 8 por el orden en que se revisan. Después se nombran con bits, de 000 a 111, y la cuenta empieza en 0.

## 3. O(N) y O(√N) (1:00)

«La mitad de N o N menos 1, en los dos casos, si se duplican las bóvedas se duplica el trabajo. Por eso la búsqueda exhaustiva es de orden **N**, una línea recta. Y no es que falte un método más astuto: sin pistas, ningún algoritmo clásico puede crecer más lento.»

«El algoritmo de Grover, de 1996, es de orden **raíz de N**. Con ocho bóvedas la diferencia es poca, 7 contra 2. Con un millón es enorme: un millón de consultas en el peor caso, contra unas 800.»

## 4. El oráculo (0:45)

«El sensor es esa función *f*: entra una bóveda *x* y sale 1 si es la de la gema, que se llama *w*, y 0 si no.»

«A esto se le llama **oráculo**, y funciona como una caja negra: se le puede preguntar, pero no mirar por dentro. Por eso el costo se mide en **consultas**, en cuántas veces se le pregunta.»

## 5. El circuito completo (1:15)

«Antes de explicar cómo lo logra Grover, este es el algoritmo completo en un solo dibujo. Los tres cables de arriba guardan la bóveda y el de abajo guarda la respuesta del sensor.»

*Mientras el video resalta cada parte:*

«Tiene cuatro partes. Las compuertas H ponen las ocho bóvedas con la misma amplitud: eso es la **superposición**. El **oráculo** marca la gema. El **difusor** hace crecer esa marca. Y al final se **mide**.»

«Oráculo y difusor forman una **iteración**, que se repite, y cada iteración es una consulta. Ahora, parte por parte.»

Para tener claro, por si preguntan:

- La superposición contiene las ocho bóvedas a la vez, pero **al medir solo se ve una**. Por eso no basta con las H: hacen falta el oráculo y el difusor.
- *f* solo responde 1 o 0. El «o exclusivo» (la suma de bits) lo hace la compuerta U_f cuando escribe esa respuesta en el qubit de abajo.
- El video abre el difusor y muestra H, una caja y H otra vez. El porqué está en las preguntas probables, al final.

Si se prefiere dibujar el circuito en la tablet en lugar de poner el video, los trazos están al final de este guion. Dibujarlo toma más o menos el doble de tiempo.

## 6. Superposición: de bóvedas a kets (1:00)

«Empecemos por la primera parte. Para un computador, cada bóveda es una cadena de bits. Con tres bits alcanzan justo ocho: la bóveda 5 es 101.»

«En el computador cuántico, cada bit se vuelve un qubit y la bóveda se escribe como un **ket**. Es una lista con una casilla por bóveda: un 1 en la casilla de la 101 y 0 en las demás.»

«Lo nuevo es que también se permiten **combinaciones** de todas las bóvedas. Cada casilla guarda entonces un número, un alfa, que se llama **amplitud**. Eso es lo que hacen las H del circuito.»

## 7. Amplitudes y regla de Born (1:00)

«Una amplitud se parece a una probabilidad, pero puede ser **negativa**. Para obtener la probabilidad se eleva al cuadrado: esa es la **regla de Born**.»

«Al principio no se sabe nada, así que todas las bóvedas tienen la misma amplitud, 1 sobre raíz de 8. Al cuadrado da un octavo **para cada una**.»

Ojo: es Born, no Bohr.

## 8. La compuerta U_f (1:30)

«Segunda parte del circuito: el oráculo. Para usar el sensor en un circuito hay que volverlo una compuerta, y toda compuerta cuántica se tiene que poder deshacer. Por eso la bóveda *x* sale igual y la respuesta se escribe en un qubit aparte, sumándole *f(x)*.»

«Es una suma de bits, así que 1 más 1 da 0. Sumar 1 es **voltear** el qubit. Entonces: si la bóveda es la de la gema, el qubit se voltea; si no, queda igual.»

«Cada uso de la compuerta es **una consulta**, aunque entren las ocho bóvedas a la vez. Pero eso no resuelve el problema: al medir sale una sola, al azar.»

El informe llama *b* a este qubit; en la animación es *y*.

## 9. El signo menos (1:00)

«El truco es preparar ese qubit en el estado **menos**, que es 0 menos 1. Para eso son la X y la H del cable de abajo. Si se voltea, queda 1 menos 0, que es lo mismo **con un signo menos adelante**.»

«Voltear un bit se convirtió en cambiar un signo. Como solo se voltea con la gema, solo la gema queda con el menos.» *Si hay tiempo, pasar a `E10_OraculoDeFase`.*

«La gema quedó **marcada**: es la única con amplitud negativa. Pero si se midiera ahora no se notaría, porque al cuadrado el signo desaparece y sigue en un octavo. Falta convertir esa marca en probabilidad.»

## 10. El difusor (1:00)

«Eso lo hace la tercera parte, el **difusor**, que refleja cada amplitud respecto al promedio. Con una sola consulta la gema pasa del 12,5 % al 78 %.»

«Marcar y reflejar es **una iteración**. Con la segunda se llega al 94,5 %. Y ahí hay que parar, porque otra iteración la bajaría al 33 %.»

«¿Por qué reflejar respecto al promedio hace crecer justo a la gema? Se ve mejor con un caso pequeño.»

## 11. El promedio, con 4 bóvedas (1:00)

«Con cuatro bóvedas, todas empiezan con amplitud un medio, que es 25 % cada una. El oráculo marca la gema: su amplitud pasa a menos un medio.»

«Ahora el promedio de las cuatro: un medio más un medio menos un medio más un medio, sobre cuatro. Da **un cuarto**.»

«Lo importante es la **distancia** de cada una a ese promedio. Las tres vacías están un cuarto por encima. La gema está tres cuartos por debajo. Es la única que quedó lejos.»

«El difusor le cambia el signo a cada distancia. Las vacías pasan de un cuarto por encima a un cuarto por debajo: quedan en cero. La gema pasa de tres cuartos por debajo a tres cuartos por encima: queda en uno. Al medir sale la gema con certeza.»

«En fórmula, el difusor es dos veces *s* por *s* menos la identidad. Falta ver de dónde sale.»

Idea para tener clara: el difusor no sabe cuál es la gema y trata igual a todas las bóvedas. Lo único que distingue a la gema es que la marca la dejó lejos del promedio, y el promedio queda cerca de la mayoría.

## 12. El estado como una flecha (1:15)

«Dos estados son perpendiculares cuando su producto interno da cero. Dos bóvedas distintas siempre lo son.»

«El estado inicial, *s*, es la suma pareja de las N bóvedas. De ahí se separan dos piezas: la gema, *w*, y la suma pareja de todas las demás, las vacías, que se llama *r*.»

«El producto de *w* con *r* es una suma de productos de *w* con bóvedas distintas de *w*. Cada término es cero, así que *w* y *r* son perpendiculares y sirven como **ejes** de un plano.»

«En ese plano, *s* es uno sobre raíz de N en la dirección de la gema, y raíz de N menos uno sobre raíz de N en la dirección de las vacías. Es una flecha casi acostada: un poco de gema y mucho de vacías.»

Notación: el video de apoyo llama |s'⟩ al estado de las vacías; el informe y las diapositivas lo llaman |r⟩, y así quedó en la animación.

## 13. Dos reflexiones (2:00)

«Como todos los estados tienen largo 1, la flecha se mueve sobre un círculo. Arriba está la gema, a la derecha las vacías, y *s* un poco por encima de la horizontal.»

«El **oráculo** le cambia el signo a la parte de la gema: la altura pasa de uno sobre raíz de N a menos uno sobre raíz de N. La flecha baja a *p*. Eso es reflejar respecto al eje de las vacías.»

«El **difusor** refleja *p* respecto a *s*, y se obtiene *A*, que queda más cerca de la gema que al principio.»

*Cuando aparece la cuenta, ir despacio, un renglón a la vez:*

«¿Cómo se escribe esa reflexión? Sea *M* el punto donde la recta de *p* a *A* corta a *s*. *M* está sobre *s*, a una distancia *d* del origen: *M* es *d* por *s*.»

«El vector de *p* a *M* es *M* menos *p*, y es perpendicular a *s*. Entonces su producto con *s* da cero, y de ahí sale que *d* es el producto de *s* con *p*.»

«Para llegar a *A* se parte de *M* y se avanza otra vez lo mismo: *A* es *M* más el vector de *p* a *M*. Al reemplazar queda dos veces *s* por *s* por *p*, menos *p*.»

«Esa es la fórmula del difusor: **dos veces s por s, menos la identidad**. Y es la misma reflexión respecto al promedio: *M* es el estado que tiene el promedio en cada bóveda, y dos veces el promedio menos el valor viejo es lo que hacían las barras.»

Notación: |p⟩ es el estado después del oráculo (O_f|s⟩ en el informe) y |A⟩ es el estado después de una iteración (D O_f|s⟩).

## 14. Cuántas iteraciones (0:45)

«Dos reflexiones seguidas dan un **giro**: cada iteración gira la flecha dos theta hacia la gema. La flecha empieza a un ángulo theta de la horizontal y tiene que llegar a la vertical, a 90 grados. Cada iteración avanza dos theta. Como theta es más o menos 1 sobre raíz de N, hacen falta más o menos **pi cuartos por raíz de N** iteraciones.»

«De ahí sale la raíz de N. Y por eso mismo hay que parar a tiempo: si se sigue girando, la flecha se pasa de la vertical y la probabilidad vuelve a bajar.»

## 15. El computador cuántico real (1:45)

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

## 16. Limitaciones y cierre (1:15)

«Tres límites. El ruido crece con el circuito. La ventaja es en **consultas**, no en tiempo de reloj: para estos tamaños un computador normal es más rápido. Y para construir el oráculo en este experimento hubo que saber dónde estaba la gema, aunque el algoritmo nunca usa ese dato.»

«Entonces, ¿Vision encuentra la gema? En teoría, con raíz de N consultas en lugar de N. En el equipo real, por ahora, con ocho bóvedas sí y con sesenta y cuatro no. La ventaja es real; falta un computador que falle menos para aprovecharla.»

---

## Si falta tiempo

Quitar en este orden: `E10_OraculoDeFase` (la idea ya está en `E09`), la segunda iteración de `E11` (decir solo el 78 % y pasar a `E12`), la segunda mitad de `E07` y la tabla del final de `E03`. Si falta mucho, `E13_Plano` se puede resumir en una frase: «el estado es una flecha entre el eje de la gema y el de las vacías».

## El circuito en la tablet (opcional, en lugar de `E05_Circuito`)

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
2. **Una H en cada uno de los tres primeros.** «Con tres qubits aparecen las ocho bóvedas con la misma amplitud.»
3. **X y luego H en el de abajo.** «Este queda en el estado menos, el que convierte el volteo en un signo.»
4. **La caja U_f, que toca las cuatro líneas.** «El oráculo marca la gema. Esta es la consulta.»
5. **La caja D, que toca solo las tres de arriba.** «El difusor convierte la marca en probabilidad. No toca la respuesta ni consulta el oráculo.»
6. **Una llave sobre las dos cajas, con "× 2".** «Una iteración es esto, y con ocho bóvedas se repite dos veces: dos consultas.»
7. **Medición en los tres de arriba.** «Al medir sale 101 con probabilidad de 94,5 %.»

## Preguntas probables

- **¿Cómo se construye el oráculo sin conocer w?** En una aplicación real se construye a partir de una condición que se puede comprobar, no de la respuesta. Comprobar si una solución sirve puede ser fácil aunque encontrarla sea difícil. En el experimento sí se usó w para armarlo.
- **Si entran todas las bóvedas a la vez, ¿por qué no basta una consulta?** Porque al medir sale una sola. Después de una consulta la gema está marcada, pero sigue en 1/8.
- **¿Por qué reflejar respecto al promedio lleva hacia la gema?** Porque la marca dejó a la gema como la única amplitud lejos del promedio, y la reflexión manda cada amplitud a la misma distancia del otro lado. Con 4 bóvedas: las vacías están 1/4 por encima del promedio y la gema 3/4 por debajo; al cambiarles el signo a esas distancias, las vacías quedan en 0 y la gema en 1.
- **¿Por qué se aplican las H otra vez dentro del difusor?** Para poder hacer la reflexión con una compuerta sencilla. Las H cambian el estado parejo |s⟩ por |000⟩, ahí se le cambia el signo a todo menos a |000⟩, y las H devuelven todo. El resultado es la reflexión respecto a |s⟩, que es la reflexión respecto al promedio.
- **¿Grover tiene dos oráculos?** No para contar consultas. La caja del medio del difusor se parece a un oráculo, pero marca el estado 000, que siempre es el mismo, y no sabe nada de la gema. Solo U_f consulta el sensor.
- **¿Qué pasa con más iteraciones?** La flecha se pasa de la vertical. Con ocho bóvedas, la tercera iteración baja la probabilidad de 94,5 % a 33 %.
- **¿Grover acierta siempre?** No, acierta con probabilidad alta. Si se mide una bóveda equivocada, el sensor lo dice con una consulta más y se repite.
- **¿Se puede mejorar raíz de N?** No. Bennett, Bernstein, Brassard y Vazirani probaron en 1997 que ningún algoritmo cuántico lo hace con menos, en orden.
- **¿Por qué en el simulador con ruido salió mejor que en el equipo real?** El ensayo no contaba lo que pierden los qubits mientras esperan su turno. Al incluir esas esperas, el simulador también deja de cumplir el criterio con 16 bóvedas.
