# Guion de la sustentación (borrador)

Vision y la búsqueda de la Gema de la Mente. Duración máxima: 20 minutos. Con las frases nuevas el guion queda al límite: unos 20 minutos contando 130 palabras por minuto y 12 segundos por parte para cambiar de video o pausarlo, y unos 18 si se habla un poco más rápido. No se ha ensayado con cronómetro, así que conviene tener claro qué quitar y la versión corta del final (están en «Si falta tiempo»).

Este texto es una base: hay que leerlo en voz alta y cambiarlo hasta que suene natural. Lo que está entre «comillas» es lo que se dice; lo demás son indicaciones.

**Cambios del 18 de diciembre.** Cada uno está marcado con **[Nuevo]**:

- Parte 3: por qué N − 1 consultas es lo mínimo.
- Parte 5: las frases van en el orden del video.
- Partes 5, 8, 11 y 13: dónde pausar el video.
- Parte 9: el nombre O_f.
- Parte 12: la altura de la flecha es el seno de theta.
- Parte 14: la probabilidad después de *k* iteraciones.
- Parte 15: implementación, simulador ideal, ruido simulado, piloto, intervalo, fidelidad y cupo.
- Parte 16: latencia por consulta, profundidad y la frase de cierre.
- Al final: qué alistar antes de empezar, qué llevar anotado, doce preguntas probables más y un mapa del código.

| Parte | Apoyo | Dura | Termina en |
|---|---|---|---|
| 1. La historia y el problema | `E01_Historia` | 1:15 | 1:15 |
| 2. Búsqueda clásica | `E02_Clasica` | 0:55 | 2:10 |
| 3. O(N) y O(√N) | `E03_Complejidad` | 1:15 | 3:25 |
| 4. El oráculo | `E04_Oraculo` | 0:40 | 4:05 |
| 5. El circuito completo | `E05_Circuito` (o la tablet) | 1:05 | 5:10 |
| 6. Superposición: de bóvedas a kets | `E06_Kets` | 0:55 | 6:05 |
| 7. Amplitudes y regla de Born | `E07_ReglaDeBorn` | 0:35 | 6:40 |
| 8. La compuerta U_f | `E08_PuertaUf` | 1:05 | 7:45 |
| 9. El signo menos | `E09_SignoMenos` (`E10_OraculoDeFase` es opcional) | 1:15 | 9:00 |
| 10. El difusor | `E11_Difusor` | 0:45 | 9:45 |
| 11. El promedio, con 4 bóvedas | `E12_Promedio` | 1:20 | 11:05 |
| 12. El estado como una flecha | `E13_Plano` | 1:35 | 12:40 |
| 13. Dos reflexiones | `E14_Reflexiones` | 2:05 | 14:45 |
| 14. Cuántas iteraciones | `E15_Iteraciones` y `E16_CuandoParar` (o las diapositivas 9, 10 y 11) | 1:10 | 15:55 |
| 15. El computador cuántico real | Diapositivas 13, 14, 16, 17 y 18 | 2:30 | 18:25 |
| 16. Comparación, limitaciones y cierre | Diapositivas 19, 20 y 21 | 1:40 | 20:05 |

El hilo: primero el problema y lo mejor que se puede hacer sin computador cuántico (partes 1 a 4); luego el circuito completo como mapa (parte 5); luego cada pieza del mapa (partes 6 a 13); y al final cuántas veces se repite y qué pasó en el equipo real.

---

## 1. La historia y el problema (1:15)

«Vision busca la Gema de la Mente. Está escondida en una de ocho bóvedas y por fuera todas son iguales. Lo único que tiene es un sensor: lo apunta a una bóveda y le responde sí o no. No le dice si está cerca ni hacia dónde seguir.»

*Cuando aparece la definición:*

«Escrito formalmente: hay una colección de N elementos sin ningún orden que ayude. Hay una función *f* que recibe una cadena de *n* bits, que aquí es la etiqueta de una bóveda, y responde 1 o 0. El objetivo es encontrar la *x* para la que *f* responde 1.»

«Se llama búsqueda **no estructurada** porque *f* es arbitraria: no promete ningún patrón que haga fácil encontrar la solución. Si las bóvedas estuvieran ordenadas, como un directorio telefónico, se podría descartar la mitad cada vez. Aquí lo único que se puede hacer es preguntar.»

## 2. Búsqueda clásica (0:55)

«Sin pistas, solo queda revisar una por una.» *Dejar correr el video.*

«Si la gema está en la segunda, son dos consultas. Si está en la tercera, son tres. Si está en la octava son **siete**, no ocho, porque después de siete respuestas "no" ya se sabe dónde está.»

«¿Cuánto cuesta en promedio? Todas las posiciones son igual de probables, así que se promedian los ocho casos: 35 sobre 8, unas 4,4 consultas. Es más o menos la mitad de las bóvedas, **N medios**. En el peor caso son **N menos 1**.»

Aclarar si hace falta: aquí las bóvedas se numeran del 1 al 8 por el orden en que se revisan. Después se nombran con bits, de 000 a 111, y la cuenta empieza en 0.

## 3. O(N) y O(√N) (1:15)

«La mitad de N o N menos 1, en los dos casos, si se duplican las bóvedas se duplica el trabajo. Por eso la búsqueda exhaustiva es de orden **N**, una línea recta. Y no es que falte un método más astuto: sin pistas, ningún algoritmo clásico puede crecer más lento.»

**[Nuevo]** «La razón: si un algoritmo que nunca se equivoca se detuviera después de N menos 2 respuestas "no", quedarían dos bóvedas sin revisar, *u* y *v*, y no podría saber en cuál de las dos está la gema. Por eso necesita N menos 1 consultas en el peor caso.»

«El algoritmo de Grover, de 1996, es de orden **raíz de N**. Con ocho bóvedas la diferencia es poca, 7 contra 2. Con un millón es enorme: un millón de consultas en el peor caso, contra unas 800.»

## 4. El oráculo (0:40)

«El sensor es esa función *f*: entra una bóveda *x* y sale 1 si es la de la gema, que se llama *w*, y 0 si no.»

«A esto se le llama **oráculo**, y funciona como una caja negra: se le puede preguntar, pero no mirar por dentro. Por eso el costo se mide en **consultas**, en cuántas veces se le pregunta.»

## 5. El circuito completo (1:05)

«Antes de explicar cómo lo logra Grover, este es el algoritmo completo en un solo dibujo. Los tres cables de arriba guardan la bóveda y el de abajo guarda la respuesta del sensor.» **[Nuevo]** *Pausar hacia el segundo 2: los nombres de los cables solo se ven al comienzo.*

*Mientras el video resalta cada parte.* **[Nuevo]** *Las frases quedaron en el orden del video:*

«Tiene cuatro partes. Las tres H de arriba ponen las ocho bóvedas con la misma amplitud: eso es la **superposición**. La X y la H del cable de abajo preparan la respuesta. El **oráculo** marca la gema. El **difusor** hace crecer esa marca.»

«Oráculo y difusor forman una **iteración**, y cada iteración es una consulta. Con ocho bóvedas se repite dos veces. Al final se **mide**: sale 101, la gema, con probabilidad de 94,5 %. Ahora, parte por parte.»

Para tener claro, por si preguntan:

- La superposición contiene las ocho bóvedas a la vez, pero **al medir solo se ve una**. Por eso no basta con las H: hacen falta el oráculo y el difusor.
- *f* solo responde 1 o 0. El «o exclusivo» (la suma de bits) lo hace la compuerta U_f cuando escribe esa respuesta en el qubit de abajo.
- El video abre el difusor y muestra H, una caja y H otra vez. El porqué está en las preguntas probables, al final.
- **[Nuevo]** En el video, el rótulo «superposición / todas iguales» queda debajo de la X y la H del cable de respuesta: señalar las tres H de arriba.

Si se prefiere dibujar el circuito en la tablet en lugar de poner el video, los trazos están al final de este guion. Dibujarlo toma más o menos el doble de tiempo.

## 6. Superposición: de bóvedas a kets (0:55)

«Empecemos por la primera parte. Para un computador, cada bóveda es una cadena de bits. Con tres bits alcanzan justo ocho: la bóveda 5 es 101.»

«En el computador cuántico, cada bit se vuelve un qubit y la bóveda se escribe como un **ket**. Es una lista con una casilla por bóveda: un 1 en la casilla de la 101 y 0 en las demás.»

«Lo nuevo es que también se permiten **combinaciones** de todas las bóvedas. Cada casilla guarda entonces un número, un alfa, que se llama **amplitud**. Eso es lo que hacen las H del circuito.»

## 7. Amplitudes y regla de Born (0:35)

«Una amplitud se parece a una probabilidad, pero puede ser **negativa**. Para obtener la probabilidad se eleva al cuadrado: esa es la **regla de Born**.»

«Al principio no se sabe nada, así que todas las bóvedas tienen la misma amplitud, 1 sobre raíz de 8. Al cuadrado da un octavo **para cada una**.»

Ojo: es Born, no Bohr.

## 8. La compuerta U_f (1:05)

«Segunda parte del circuito: el oráculo. Para usar el sensor en un circuito hay que volverlo una compuerta, y toda compuerta cuántica se tiene que poder deshacer. Por eso la bóveda *x* sale igual y la respuesta se escribe en un qubit aparte, sumándole *f(x)*.»

**[Nuevo]** *Pausar hacia el segundo 11: la tabla de f(x) y la suma se ve solo unos tres segundos.*

«Es una suma de bits, así que 1 más 1 da 0. Sumar 1 es **voltear** el qubit. Entonces: si la bóveda es la de la gema, el qubit se voltea; si no, queda igual.»

«Cada uso de la compuerta es **una consulta**, aunque entren las ocho bóvedas a la vez. Pero eso no resuelve el problema: al medir sale una sola, al azar.»

El informe llama *b* a este qubit; en la animación es *y*.

## 9. El signo menos (1:15)

«El truco es preparar ese qubit en el estado **menos**, que es 0 menos 1. Para eso son la X y la H del cable de abajo. Si se voltea, queda 1 menos 0, que es lo mismo **con un signo menos adelante**.»

«Voltear un bit se convirtió en cambiar un signo. Como solo se voltea con la gema, solo la gema queda con el menos.» *Si hay tiempo, pasar a `E10_OraculoDeFase`.*

**[Nuevo]** «Cambiarle el signo solo a la gema se escribe O_f y se llama **oráculo de fase**. No es otra consulta: es lo que hace U_f cuando la respuesta está en el estado menos.» *Decirlo aunque no se muestre `E10`, porque O_f vuelve a aparecer en las diapositivas 6 a 9. En `E14` no sale ese nombre: el estado después del oráculo se llama |p⟩.*

«La gema quedó **marcada**: es la única con amplitud negativa. Pero si se midiera ahora no se notaría, porque al cuadrado el signo desaparece y sigue en un octavo. Falta convertir esa marca en probabilidad.»

## 10. El difusor (0:45)

«Eso lo hace la tercera parte, el **difusor**, que refleja cada amplitud respecto al promedio. Con una sola consulta la gema pasa del 12,5 % al 78 %.»

«Marcar y reflejar es **una iteración**. Con la segunda se llega al 94,5 %. Y ahí hay que parar, porque otra iteración la bajaría al 33 %.»

«¿Por qué reflejar respecto al promedio hace crecer justo a la gema? Se ve mejor con un caso pequeño.»

## 11. El promedio, con 4 bóvedas (1:20)

**[Nuevo]** *El video va más rápido que el texto. Pausar en los segundos 6 (la gema en menos un medio), 10 (el promedio, un cuarto), 14 (las distancias al promedio) y 19 (las barras ya reflejadas).*

«Con cuatro bóvedas, todas empiezan con amplitud un medio, que es 25 % cada una. El oráculo marca la gema: su amplitud pasa a menos un medio.»

«Ahora el promedio de las cuatro: un medio más un medio menos un medio más un medio, sobre cuatro. Da **un cuarto**.»

«Lo importante es la **distancia** de cada una a ese promedio. Las tres vacías están un cuarto por encima. La gema está tres cuartos por debajo. Es la única que quedó lejos.»

«El difusor le cambia el signo a cada distancia. Las vacías pasan de un cuarto por encima a un cuarto por debajo: quedan en cero. La gema pasa de tres cuartos por debajo a tres cuartos por encima: queda en uno. Al medir sale la gema con certeza.»

«En fórmula, el difusor es dos veces *s* por *s* menos la identidad. Falta ver de dónde sale.»

Idea para tener clara: el difusor no sabe cuál es la gema y trata igual a todas las bóvedas. Lo único que distingue a la gema es que la marca la dejó lejos del promedio, y el promedio queda cerca de la mayoría.

## 12. El estado como una flecha (1:35)

«Dos estados son perpendiculares cuando su producto interno da cero. Dos bóvedas distintas siempre lo son.»

**[Nuevo]** Por si preguntan por la pantalla: la flecha ⟹ va en un solo sentido, pero es la definición de perpendicular y vale en los dos. Y en el segundo renglón, ⟨j|k⟩, *j* y *k* son nombres de bóvedas; esa *k* no es el número de iteraciones.

«El estado inicial, *s*, es la suma pareja de las N bóvedas. De ahí se separan dos piezas: la gema, *w*, y la suma pareja de todas las demás, las vacías, que se llama *r*.»

«El producto de *w* con *r* es una suma de productos de *w* con bóvedas distintas de *w*. Cada término es cero, así que *w* y *r* son perpendiculares y sirven como **ejes** de un plano.»

«En ese plano, *s* es uno sobre raíz de N en la dirección de la gema, y raíz de N menos uno sobre raíz de N en la dirección de las vacías. Es una flecha casi acostada: un poco de gema y mucho de vacías.»

**[Nuevo]** «Esa altura, uno sobre raíz de N, es el **seno** del ángulo theta que forma la flecha con la horizontal. Cuando N es grande el ángulo es pequeño, y el seno y el ángulo casi coinciden: theta es más o menos uno sobre raíz de N.»

Notación: el video de apoyo llama |s'⟩ al estado de las vacías; el informe y las diapositivas lo llaman |r⟩, y así quedó en la animación.

## 13. Dos reflexiones (2:05)

«Como todos los estados tienen largo 1, la flecha se mueve sobre un círculo. Arriba está la gema, a la derecha las vacías, y *s* un poco por encima de la horizontal.»

«El **oráculo** le cambia el signo a la parte de la gema: la altura pasa de uno sobre raíz de N a menos uno sobre raíz de N. La flecha baja a *p*. Eso es reflejar respecto al eje de las vacías.»

«El **difusor** refleja *p* respecto a *s*, y se obtiene *A*, que queda más cerca de la gema que al principio.»

*Cuando aparece la cuenta, ir despacio, un renglón a la vez.* **[Nuevo]** *Pausar en los segundos 23 (M es d por s), 33 (d es el producto de s con p), 42 (el último renglón de la cuenta), 45 (el recuadro con la fórmula del difusor) y al terminar. Si hace falta, también en el 11, cuando aparece p, y en el 19, cuando aparece A.*

«¿Cómo se escribe esa reflexión? Sea *M* el punto donde la recta de *p* a *A* corta a *s*. *M* está sobre *s*, a una distancia *d* del origen: *M* es *d* por *s*.»

«El vector de *p* a *M* es *M* menos *p*, y es perpendicular a *s*. Entonces su producto con *s* da cero, y de ahí sale que *d* es el producto de *s* con *p*.»

«Para llegar a *A* se parte de *M* y se avanza otra vez lo mismo: *A* es *M* más el vector de *p* a *M*. Al reemplazar queda dos veces *s* por *s* por *p*, menos *p*.»

«Esa es la fórmula del difusor: **dos veces s por s, menos la identidad**. Y es la misma reflexión respecto al promedio: *M* es el estado que tiene el promedio en cada bóveda, y dos veces el promedio menos el valor viejo es lo que hacían las barras.»

Notación: |p⟩ es el estado después del oráculo (O_f|s⟩ en el informe) y |A⟩ es el estado después de una iteración (D O_f|s⟩).

## 14. Cuántas iteraciones (1:10)

**[Nuevo]** *Dos videos nuevos, para hablar encima con estas mismas frases: `E15_Iteraciones` (22 s) con la primera, y `E16_CuandoParar` (36 s) con las otras tres. No agregan tiempo. Con 8 bóvedas la flecha queda en 62° después de una iteración y en 103,5° después de dos: se pasa un poco de la vertical, pero es lo más cerca que puede quedar, porque los pasos son siempre de 2 theta. Por eso da 94,5 % y no 100 %. Con una tercera queda en 145° y baja a 33 %.*

«Dos reflexiones seguidas dan un **giro**: cada iteración gira la flecha dos theta hacia la gema. La flecha empieza a un ángulo theta de la horizontal y tiene que llegar a la vertical, a 90 grados.»

**[Nuevo]** «Después de *k* iteraciones el ángulo es 2k más 1, por theta, y la probabilidad de encontrar la gema es el cuadrado de la altura: **seno al cuadrado de (2k + 1) theta**.»

«Como theta es más o menos 1 sobre raíz de N, para llegar a 90 grados hacen falta más o menos **pi cuartos por raíz de N** iteraciones.»

«De ahí sale la raíz de N. Y por eso mismo hay que parar a tiempo: si se sigue girando, la flecha se pasa de la vertical y la probabilidad vuelve a bajar.»

## 15. El computador cuántico real (2:30)

**[Nuevo]** *Diapositivas 13 y 14, «Implementación» y «Prueba reproducible en el simulador ideal»:*

«Todo está implementado: la búsqueda clásica en Python y Grover en Qiskit, con el oráculo como caja negra. Ninguno de los dos conoce *w*: solo consultan el sensor. En el simulador ideal, con la misma gema para los dos, los aciertos coinciden con la teoría: con ocho bóvedas, 938 de 1000, frente a 945 esperados.»

**[Nuevo]** *Diapositivas 16 y 17, «Ensayo con ruido simulado» y «Diseño del experimento»:*

«Pero eso es en un computador perfecto. Antes de usar uno real se ensayó en un simulador con el ruido de ese equipo: los aciertos caen de 97,6 % con cuatro bóvedas a 3,6 % con sesenta y cuatro. El criterio de éxito se fijó antes de enviar: que al menos la mitad de los disparos encontrara la gema. Y primero se envió un piloto de 1000 disparos con cuatro y ocho bóvedas, que acertó el 94 % y el 68,8 %.»

*Diapositiva 18, «Resultados en el dispositivo».* **[Nuevo]** *Leer la fila roja, que es la del equipo real:*

«El equipo real es `ibm_kingston`, con 4000 disparos por tamaño. El criterio se cumple hasta ocho bóvedas: 93,4 % con cuatro y 61,2 % con ocho. Con dieciséis baja a 17,3 %, y con sesenta y cuatro ya casi da lo mismo que escoger al azar.»

**[Nuevo]** «Con 4000 disparos, el intervalo de confianza del 95 % mide a lo sumo 1,5 puntos a cada lado. La fidelidad con la distribución ideal baja de 0,93 a 0,04. Y las dos rondas usaron 12 segundos de procesador, el 2 % del cupo.»

«¿Por qué falla, si con sesenta y cuatro bóvedas solo son seis consultas? Porque el ruido no depende de las consultas sino del **tamaño del circuito**. Cada compuerta de dos qubits falla un poco, y de 4 a 64 bóvedas se pasa de 7 a más de 2000.»

Para tener a mano (es la fila roja de la diapositiva 18; las compuertas de dos qubits están en rojo debajo del eje de la gráfica):

| n | Bóvedas | Teórico | Equipo real | Al azar | Compuertas de dos qubits |
|---|---|---|---|---|---|
| 2 | 4 | 100 % | 93,4 % | 25 % | 7 |
| 3 | 8 | 94,5 % | 61,2 % | 12,5 % | 54 |
| 4 | 16 | 96,1 % | 17,3 % | 6,3 % | 252 |
| 5 | 32 | 99,9 % | 5,7 % | 3,1 % | 733 |
| 6 | 64 | 99,7 % | 2,1 % | 1,6 % | 2090 |

**[Nuevo]** Las otras filas de la diapositiva 18: «Simulado» es el ensayo con el ruido simulado, y «Con esperas» incluye además lo que pierden los qubits mientras esperan su turno. El piloto está en la leyenda. La fidelidad no está en ninguna diapositiva: hay que llevarla anotada (está más abajo).

## 16. Comparación, limitaciones y cierre (1:40)

**[Nuevo]** *Diapositiva 19, «Comparación con el algoritmo clásico»:*

«¿Y en tiempo? Sin espera, la búsqueda clásica es más rápida que un disparo de Grover. Si cada consulta tarda más que un umbral, *d* estrella, que está entre 0,6 y 2,4 microsegundos en el peor caso, la búsqueda clásica pasa a tardar más que un disparo; se comprobó poniendo una espera en el sensor con `time.sleep`. Y como Grover puede fallar y hay que repetirlo, el umbral real es mayor.»

*Diapositiva 20, «Limitaciones».* **[Nuevo]** *Se agregó la profundidad:*

«Tres límites. El ruido crece con el circuito: las compuertas de dos qubits pasan de 7 a 2090 y la profundidad de 34 a 4750. La ventaja es en **consultas**, no en tiempo de reloj: para estos tamaños un computador normal es más rápido. Y para construir el oráculo en este experimento hubo que saber dónde estaba la gema, aunque el algoritmo nunca usa ese dato.»

*Diapositiva 21, «Conclusiones».* **[Nuevo]** *Cambió el final de la tercera frase:*

«Entonces, ¿Vision encuentra la gema? En teoría, con raíz de N consultas en lugar de N. En el equipo real, por ahora, hasta ocho bóvedas sí; desde dieciséis, no. La ventaja es real; falta un computador que falle menos para aprovecharla.»

---

## Antes de empezar

**[Nuevo]** Los 16 videos en una sola carpeta y en orden; el PDF de las diapositivas ya abierto en modo presentación; y probar un video en el equipo del salón. Si un video falla, hay una diapositiva que dice lo mismo: la 6 por `E09`, la 7 por `E11` y `E12`, la 8 por `E05`, la 9 por `E13`, `E14` y `E15`, y la 10 y la 11 por `E16`.

## Para llevar anotado

**[Nuevo]** Lo que no está en ninguna diapositiva:

- Fidelidad en `ibm_kingston`: 0,934 con 4 bóvedas; 0,820 con 8; 0,344 con 16; 0,070 con 32 y 0,041 con 64.
- Pausas de los videos: `E05` en el segundo 2; `E08` en el 11; `E12` en el 6, 10, 14 y 19; `E14` en el 23, 33, 42 y 45.

## Si falta tiempo

**[Nuevo]** Punto de control: al terminar la parte 13, «Dos reflexiones», el reloj debería ir por 14:45 o antes, porque las partes 14 a 16 toman algo más de 5 minutos. Si va por 16:00 o más, decir la parte 14 y después esta versión corta de las partes 15 y 16, que toma más o menos un minuto, sobre las diapositivas 18 y 21:

«Todo está implementado en Python y en Qiskit, y en el simulador ideal los aciertos coinciden con la teoría. Antes de usar el equipo real se ensayó con ruido simulado, se fijó el criterio, que al menos la mitad de los disparos encontrara la gema, y se envió un piloto. En `ibm_kingston`, con 4000 disparos por tamaño, el criterio se cumple hasta ocho bóvedas: 93,4 % con cuatro y 61,2 % con ocho; con dieciséis baja a 17,3 %. El intervalo del 95 % mide a lo sumo 1,5 puntos a cada lado, la fidelidad baja de 0,93 a 0,04 y se usó el 2 % del cupo. El ruido no crece con las consultas sino con el circuito: de 7 a 2090 compuertas de dos qubits. Y en tiempo, la búsqueda clásica es más rápida, a menos que cada consulta tarde más de unos microsegundos; se comprobó con `time.sleep`.»

Y cerrar con la frase de la diapositiva 21.

Quitar en este orden: `E10_OraculoDeFase` (la idea ya está en `E09`), la segunda iteración de `E11` (decir solo el 78 % y pasar a `E12`), la segunda mitad de `E07` y la tabla del final de `E03`. Si falta mucho, `E13_Plano` se puede resumir en una frase: «el estado es una flecha entre el eje de la gema y el de las vacías».

**[Nuevo]** Lo que no conviene quitar, porque son requisitos del proyecto y cada uno es una sola frase: la razón de N − 1 (parte 3); la implementación, el simulador ideal, el ensayo con ruido, el piloto, el criterio, el intervalo, la fidelidad y el cupo (parte 15); y la latencia (parte 16).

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

**[Nuevo]** Más preguntas probables:

- **¿Cuál es la diferencia entre U_f y O_f? ¿Son dos consultas?** Es una sola consulta. U_f es la puerta que está en el circuito: actúa sobre n + 1 qubits y escribe f(x) en el qubit de respuesta. Cuando ese qubit está en el estado menos, lo único que le pasa a la bóveda es un signo, (−1)^f(x), y a ese efecto se le llama O_f. Se usa en las cuentas para no escribir un qubit que no cambia.
- **¿Por qué N − 1 consultas es lo mínimo para un algoritmo clásico?** Mientras el sensor responde «no», una estrategia determinista hace siempre las mismas preguntas. Después de N − 2 respuestas «no» quedan dos bóvedas sin preguntar, u y v, y las dos dan exactamente la misma información. Si parara ahí, anunciaría la misma bóveda en los dos casos y fallaría en uno.
- **¿Cómo se construye U_f con compuertas?** Se aplica X a los qubits donde w tiene un 0; así todos quedan en 1 solo cuando x = w. Luego una X multicontrolada voltea el qubit de respuesta, y se repiten las X para dejar la bóveda como estaba. En el código es `construir_oraculo(n, w)`, que se entrega como una sola puerta con la etiqueta U_f.
- **¿Por qué la probabilidad es el cuadrado de la amplitud? ¿Qué significa P_k = |⟨w|(D O_f)^k|s⟩|²?** El cuadrado hace que las probabilidades sumen 1: por Pitágoras, altura² + ancho² = 1; sin el cuadrado, a 45 grados, 0,71 + 0,71 da 1,41. La fórmula se lee de derecha a izquierda: se parte de s, se aplica k veces la iteración (primero el oráculo y luego el difusor), el producto con w da la altura de la flecha y el cuadrado la vuelve probabilidad. Con k = 0 da 1/N, que es el azar.
- **¿Por qué el seno de theta es más o menos theta? ¿De dónde sale el piso en k?** En un círculo de radio 1, el ángulo en radianes es el largo del arco y el seno es la altura; cuando el ángulo es pequeño casi coinciden (con 16 bóvedas, 0,25 contra 0,2527). La flecha tiene que llegar a 90 grados: (2k + 1) theta ≈ π/2 da k ≈ π/(4 theta) − 1/2. El entero más cercano a eso es el piso de π/(4 theta), y con theta ≈ 1/√N queda el piso de (π/4)√N.
- **¿Cómo se calculó el intervalo de confianza y qué mide?** Cada disparo acierta o no, así que los aciertos siguen una binomial. Se usa la aproximación normal: la proporción de aciertos ± 1,96 por la raíz de p(1 − p)/M, con M = 4000; la mitad del ancho es de 1,5 puntos como máximo. Solo mide el error de muestreo: el piloto y la ronda principal difieren 7,6 puntos con 8 bóvedas, más de lo que dice el intervalo.
- **¿Por qué el criterio del 50 %? ¿Cambió algo al pasar a `ibm_kingston`?** Con al menos la mitad de aciertos, ninguna otra bóveda puede salir más veces que la gema; los intentos hasta acertar siguen una geométrica de media 1/p, que es 2 o menos; y el umbral separa lo que predecía el ensayo (60,5 % con 16 bóvedas y 26,1 % con 32). `ibm_marrakesh` no estaba disponible ese día; el ensayo se repitió con el modelo de `ibm_kingston` antes de ver resultados, y el criterio, los disparos y las rondas no cambiaron.
- **¿Qué es la fidelidad y en qué se diferencia de la fracción de aciertos?** Compara toda la distribución medida con la ideal: F = (suma de las raíces de p_x por q_x)², que vale 1 si coinciden. La fracción de aciertos solo mira la bóveda w. En el dispositivo bajó de 0,934 con 4 bóvedas a 0,041 con 64.
- **¿Qué es la latencia d y para qué el `time.sleep`?** Si cada consulta clásica tarda d de más, la búsqueda tarda t_c + q·d, y supera un disparo cuando d es mayor que d* = (t_q − t_c)/q: entre 0,6 y 2,4 microsegundos en el peor caso. Se comprobó poniendo `time.sleep(d)` dentro del sensor: con la menor espera ya se cruza. Pero `time.sleep(1e-7)` dura en realidad unos 0,6 milisegundos, así que confirma el cruce sin poder ubicar el umbral con precisión.
- **¿Qué pasaría con más qubits?** Las compuertas de dos qubits se multiplican por un factor de entre 3 y 8 con cada qubit (7, 54, 252, 733 y 2090), y con 64 bóvedas el circuito ya dura más que T2, así que con el equipo actual sería peor. La ventaja es cuadrática, no exponencial: para que compense harían falta N muy grandes y tasas de error mucho menores.
- **El video muestra el difusor como 2|000⟩⟨000| − I y el código le cambia el signo solo a |000⟩. ¿Importa?** No. La diferencia es un menos que multiplica a todo el estado, una fase global, y no cambia ninguna probabilidad.
- **¿Por qué la profundidad no es igual en dos diapositivas (4739 y 4750)?** La de «Del circuito ideal al dispositivo» se calculó con la calibración que trae el modelo del equipo, y la de «Limitaciones» con la del día del experimento. Las compuertas de dos qubits son las mismas y la diferencia es de menos del 1 %.

## Si preguntan por el código

**[Nuevo]** En los 20 minutos basta con las dos frases de la parte 15, sobre las diapositivas 13 y 14. Sobre el ciclo de la diapositiva 13 se puede decir: «este ciclo es la iteración del video: una consulta al oráculo y un difusor, k veces».

| Archivo | Qué hace | Línea |
|---|---|---|
| `sensor.py` | `f` responde 1 solo en la gema; `consultar` es el único acceso a w y cuenta cada consulta | 24 |
| `clasico.py` | Revisa en orden y nunca consulta la última bóveda: por eso son N − 1 en el peor caso | 18 |
| `oraculo.py` | X donde w tiene un 0, X multicontrolada sobre la respuesta y X otra vez; sale como un bloque «U_f» | 21 |
| `grover.py` | `iteraciones_optimas` (k) y `probabilidad_teorica`; el difusor (H, X, Z multicontrolada, X, H); el circuito, con la respuesta en el estado menos y el ciclo | 20, 26, 32 y 51 |
| `comparacion.py` | La misma gema para los dos, semilla 2026, y cuenta las consultas de cada uno | 17 |
| `hardware.py` | El criterio (`CRITERIO = 0.5`), el intervalo (`intervalo_95`) y que solo envía con `--enviar` | 38 y 146 |

Si pide verlo funcionar: `python comparacion.py` desde la carpeta `codigo`, con el Python `base` de miniconda, que tiene Qiskit Aer. El entorno `qiskit_env` no lo tiene y falla con «No module named 'qiskit_aer'». Tarda unos 17 segundos y solo imprime. No ejecutar en vivo `grover.py`: guarda una figura con matplotlib, que el Python `base` no tiene, y falla. Tampoco `hardware.py --enviar`.
