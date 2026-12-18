"""Proyecto -- Vision y la Gema: animaciones para la sustentación (Manim).

Cada escena es un video corto, sin voz, que termina en un cuadro fijo para poder
seguir hablando encima. Para poner una imagen del personaje en la primera escena,
guardarla como imagenes/vision.png (con fondo transparente) y volver a renderizar.
"""

import os
from pathlib import Path

os.environ["PATH"] = (os.path.join(os.environ.get("APPDATA", ""), "TinyTeX", "bin", "windows")
                      + os.pathsep + os.environ["PATH"])

from manim import *  # noqa: E402
from PIL import Image  # noqa: E402

AQUI = Path(__file__).resolve().parent
IMAGEN = AQUI / "imagenes" / "vision.png"

FONDO, AZUL, AMARILLO = "#0e1117", "#58c4dd", "#ffd866"
VERDE, ROJO, GRIS, BLANCO = "#83c167", "#fc6255", "#8b949e", "#f0f6fc"
config.background_color = FONDO
LETRA = "Segoe UI"


def texto(t, tam=30, color=BLANCO, **k):
    # Se dibuja grande y se reduce: así las letras quedan bien espaciadas
    return Text(t, font=LETRA, font_size=tam * 3, color=color, **k).scale(1 / 3)


def titulo(t):
    return texto(t, 38).to_edge(UP, buff=0.35)


def boveda(etiqueta, lado=1.15, tam=26):
    """Puerta de bóveda con su perilla y la etiqueta debajo."""
    puerta = RoundedRectangle(corner_radius=0.12, width=lado, height=lado, color=GRIS,
                              stroke_width=3, fill_color="#1b222c", fill_opacity=1)
    perilla = VGroup(Circle(radius=lado * 0.24, color=GRIS, stroke_width=3),
                     *[Line(ORIGIN, lado * 0.24 * (RIGHT * np.cos(a) + UP * np.sin(a)), color=GRIS, stroke_width=3)
                       for a in np.arange(6) * PI / 3])
    nombre = texto(etiqueta, tam, GRIS).next_to(puerta, DOWN, buff=0.14)
    g = VGroup(puerta, perilla, nombre)
    g.puerta, g.perilla, g.nombre = puerta, perilla, nombre
    return g


def gema(tam=0.3):
    """Gema amarilla con facetas."""
    borde = RegularPolygon(6, color=AMARILLO, fill_color=AMARILLO, fill_opacity=0.85, stroke_width=2).scale(tam)
    centro = RegularPolygon(6, color=FONDO, fill_opacity=0, stroke_width=2).scale(tam * 0.5)
    facetas = VGroup(*[Line(a, b, color=FONDO, stroke_width=2)
                       for a, b in zip(borde.get_vertices(), centro.get_vertices())])
    return VGroup(borde, centro, facetas)


def sensor(tam=0.22):
    return Triangle(color=AZUL, fill_color=AZUL, fill_opacity=1).scale(tam).rotate(PI)


class E01_Historia(Scene):
    """Ocho bóvedas, una gema y un sensor que solo dice sí o no."""

    def construct(self):
        g = gema(0.9)
        nombre = texto("La Gema de la Mente", 40, AMARILLO).next_to(g, DOWN, buff=0.5)
        self.play(GrowFromCenter(g), run_time=1.2)
        self.play(FadeIn(nombre, shift=UP * 0.2), Rotate(g, PI / 3), run_time=1)
        self.wait(1)

        bovedas = VGroup(*[boveda(format(i, "03b")) for i in range(8)]).arrange(RIGHT, buff=0.38).shift(DOWN * 1.6)
        self.play(FadeOut(nombre), LaggedStart(*[FadeIn(b, shift=UP * 0.3) for b in bovedas], lag_ratio=0.08))
        self.play(g.animate.scale(0.3).move_to(bovedas[5].puerta), run_time=1)
        g.set_z_index(-1)
        self.play(FadeOut(g, scale=0.3), run_time=0.4)
        self.wait(0.5)

        if IMAGEN.exists():
            foto = Image.open(IMAGEN).convert("RGBA")
            foto = foto.crop(foto.getchannel("A").getbbox())        # sin el margen transparente
            personaje = ImageMobject(np.array(foto))
            personaje.scale_to_fit_height(2.75)
        else:                                       # sin imagen: el sensor, como un visor
            personaje = VGroup(Circle(radius=0.75, color=AZUL, stroke_width=6),
                               Circle(radius=0.38, color=AZUL, fill_color=AZUL, fill_opacity=0.35))
        personaje.move_to(bovedas[1].get_center() * RIGHT + UP * 1.7)
        pregunta = texto("¿En cuál bóveda está?", 38).to_edge(UP, buff=0.35)
        self.play(FadeIn(personaje, shift=RIGHT * 0.5), FadeIn(pregunta))

        def haz(b):
            p = b.puerta
            return Polygon(personaje.get_bottom(), p.get_corner(UL), p.get_corner(UR),
                           color=AZUL, fill_color=AZUL, fill_opacity=0.25, stroke_width=0)

        for i in (1, 3, 6):
            self.play(personaje.animate.set_x(bovedas[i].get_x()), run_time=0.7)
            rayo = haz(bovedas[i])
            no = texto("no", 34, ROJO).move_to(bovedas[i].puerta)
            self.play(FadeIn(rayo), run_time=0.3)
            self.play(bovedas[i].perilla.animate.set_opacity(0.15), FadeIn(no, scale=1.4), run_time=0.4)
            self.play(FadeOut(rayo), run_time=0.3)
        reglas = VGroup(texto("El sensor solo responde sí o no.", 30),
                        texto("No da pistas de qué tan cerca está.", 30, GRIS)).arrange(DOWN, buff=0.18)
        reglas.move_to(DOWN * 3.2)
        self.play(FadeIn(reglas, shift=UP * 0.2))
        self.wait(2)

        # El mismo problema, escrito formalmente
        self.play(*[FadeOut(m) for m in self.mobjects])
        cab = titulo("Búsqueda no estructurada")
        objetivo = VGroup(texto("Objetivo: encontrar x tal que", 30), MathTex(r"f(x)=1", font_size=44)).arrange(RIGHT, buff=0.2)
        filas = VGroup(
            VGroup(texto("Una colección de N elementos, sin ningún orden que ayude", 30),
                   texto("las 8 bóvedas: N = 8", 24, GRIS)),
            VGroup(MathTex(r"f:\{0,1\}^n\to\{0,1\}", font_size=46),
                   texto("el sensor: recibe una bóveda (n = 3 bits) y responde 1 o 0", 24, GRIS)),
            VGroup(objetivo, texto("la bóveda de la gema, que se llama w", 24, GRIS)))
        for f in filas:
            f.arrange(DOWN, buff=0.14)
        filas.arrange(DOWN, buff=0.5).move_to(UP * 0.75)
        nota = VGroup(texto("No estructurada: f es arbitraria.", 30, AMARILLO),
                      texto("No promete ningún patrón que haga fácil encontrar la solución.", 28)).arrange(DOWN, buff=0.16)
        nota.move_to(DOWN * 2.75)
        marco = SurroundingRectangle(nota, color=AMARILLO, buff=0.25, corner_radius=0.12, stroke_width=3)
        self.play(FadeIn(cab))
        for f in filas:
            self.play(FadeIn(f[0], shift=UP * 0.15), run_time=0.8)
            self.play(FadeIn(f[1]), run_time=0.5)
            self.wait(0.8)
        self.play(Create(marco), FadeIn(nota))
        self.wait(2)


class E02_Clasica(Scene):
    """Por qué la búsqueda clásica cuesta N - 1 en el peor caso y cerca de N/2 en promedio."""

    def construct(self):
        self.add(titulo("Búsqueda clásica: revisar una por una"))
        bovedas = VGroup(*[boveda(str(i + 1)) for i in range(8)]).arrange(RIGHT, buff=0.38).move_to(UP * 1.6)
        self.play(LaggedStart(*[FadeIn(b) for b in bovedas], lag_ratio=0.06))
        base, alto = -2.75, 0.26                    # altura de las barras: una unidad por consulta
        linea = Line(LEFT * 6.1, RIGHT * 6.1, color=GRIS, stroke_width=2).set_y(base)
        pos = texto("posición de la gema", 22, GRIS).next_to(linea, DOWN, buff=0.12).align_to(linea, RIGHT)
        self.play(Create(linea), FadeIn(pos))
        consultas = [1, 2, 3, 4, 5, 6, 7, 7]

        def barra(i):
            h = consultas[i] * alto
            r = Rectangle(width=0.8, height=h, stroke_width=0, fill_color=AZUL, fill_opacity=0.85)
            r.move_to([bovedas[i].get_x(), base + h / 2, 0])
            numero = texto(str(consultas[i]), 26).next_to(r, UP, buff=0.07)
            tapa = BackgroundRectangle(numero, color=FONDO, fill_opacity=1, buff=0.04)   # para que la guía no lo tache
            return VGroup(r, tapa, numero).set_z_index(2)

        barras = {}
        for p, ritmo in ((2, 0.5), (3, 0.4), (8, 0.3)):
            caso = texto(f"La gema está en la bóveda {p}", 28, AMARILLO).move_to([-3.4, 0.25, 0])
            cuenta = VGroup(texto("consultas:", 28), Integer(0, font_size=44, color=AZUL)).arrange(RIGHT, buff=0.2)
            cuenta.move_to([3.6, 0.25, 0])
            s = sensor().next_to(bovedas[0], UP, buff=0.12)
            self.play(FadeIn(caso), FadeIn(cuenta), FadeIn(s), run_time=0.5)
            marcas = VGroup()
            for k in range(min(p, 7)):
                si = k + 1 == p
                if k:
                    self.play(s.animate.set_x(bovedas[k].get_x()), run_time=ritmo * 0.7)
                m = texto("sí" if si else "no", 32, VERDE if si else ROJO).move_to(bovedas[k].puerta)
                cuenta[1].set_value(k + 1)
                self.play(bovedas[k].perilla.animate.set_opacity(0.12), FadeIn(m, scale=1.3),
                          bovedas[k].puerta.animate.set_stroke(VERDE if si else ROJO), run_time=ritmo)
                marcas.add(m)
            if p == 8:                              # la última no se consulta: queda por descarte
                nota = texto("las otras 7 dijeron «no»: tiene que ser esta", 26, VERDE).move_to([-2.2, 0.25, 0])
                self.play(FadeOut(s), FadeOut(caso), run_time=0.4)
                self.play(bovedas[7].puerta.animate.set_stroke(VERDE), FadeIn(nota))
                caso = nota
                self.wait(1.2)
            g = gema(0.27).move_to(bovedas[p - 1].puerta)
            quitar = [FadeOut(marcas[-1])] if p < 8 else [bovedas[7].perilla.animate.set_opacity(0.12)]
            self.play(GrowFromCenter(g), *quitar, run_time=0.6)
            barras[p - 1] = barra(p - 1)
            self.play(GrowFromEdge(barras[p - 1], DOWN), run_time=0.6)
            self.wait(0.6)
            resto = marcas[:-1] if p < 8 else marcas
            self.play(FadeOut(g), FadeOut(resto), FadeOut(caso), FadeOut(cuenta), *([FadeOut(s)] if p < 8 else []),
                      *[b.perilla.animate.set_opacity(1).set_fill(opacity=0) for b in bovedas],
                      *[b.puerta.animate.set_stroke(GRIS) for b in bovedas], run_time=0.5)

        igual = texto("Todas las posiciones son igual de probables", 28).move_to([0, 0.25, 0])
        faltan = [i for i in range(8) if i not in barras]
        for i in faltan:
            barras[i] = barra(i)
        self.play(FadeIn(igual), LaggedStart(*[GrowFromEdge(barras[i], DOWN) for i in faltan], lag_ratio=0.15))
        self.wait(1)
        prom = MathTex(r"\text{promedio} = \frac{1+2+3+4+5+6+7+7}{8} = \frac{35}{8} \approx 4{,}4",
                       font_size=40, color=AMARILLO).move_to([0, 0.22, 0])
        y = base + 35 / 8 * alto
        guia = DashedLine([-6.1, y, 0], [6.1, y, 0], color=AMARILLO, stroke_width=4)
        self.play(FadeOut(igual), run_time=0.4)
        self.play(Write(prom), run_time=1.5)
        self.play(Create(guia))
        self.wait(1.5)
        fin = VGroup(MathTex(r"\text{en promedio: cerca de } N/2", font_size=42, color=AMARILLO),
                     MathTex(r"\text{en el peor caso: } N-1", font_size=42, color=AZUL)).arrange(RIGHT, buff=1.4)
        fin.move_to([0, -3.5, 0])
        self.play(FadeOut(pos), FadeIn(fin, shift=UP * 0.2))
        self.wait(2)


class E03_Complejidad(Scene):
    """O(N) de la búsqueda exhaustiva frente a O(raíz de N) de Grover."""

    def construct(self):
        self.add(titulo("¿Cómo crece el número de consultas?"))
        ejes = Axes(x_range=[0, 100, 20], y_range=[0, 100, 20], x_length=6.2, y_length=4.9,
                    axis_config={"color": GRIS, "stroke_width": 2, "include_numbers": True, "font_size": 24,
                                 "tip_width": 0.15, "tip_height": 0.15}).move_to([-3.2, -0.25, 0])
        nx = texto("número de bóvedas N", 24, GRIS).next_to(ejes, DOWN, buff=0.15)
        ny = texto("consultas", 24, GRIS).next_to(ejes.y_axis, UP, buff=0.1)
        self.play(Create(ejes), FadeIn(nx), FadeIn(ny))

        recta = ejes.plot(lambda n: n, x_range=[0, 100], color=ROJO, stroke_width=6)
        curva = ejes.plot(lambda n: np.sqrt(n), x_range=[0, 100, 0.5], color=AZUL, stroke_width=6)
        l1 = VGroup(texto("búsqueda exhaustiva", 28, ROJO), MathTex("O(N)", font_size=54, color=ROJO))
        l1.arrange(DOWN, buff=0.15).move_to([3.9, 2.0, 0])
        l2 = VGroup(texto("algoritmo de Grover", 28, AZUL), MathTex(r"O(\sqrt N)", font_size=54, color=AZUL))
        l2.arrange(DOWN, buff=0.15).move_to([3.9, 0.45, 0])
        self.play(Create(recta), FadeIn(l1), run_time=2)
        mejor = VGroup(texto("sin pistas, ningún método", 23, GRIS),
                       texto("clásico puede crecer más lento", 23, GRIS)).arrange(DOWN, buff=0.08).next_to(l1, DOWN, buff=0.15)
        mejor.set_x(3.9)
        self.play(FadeIn(mejor))
        self.wait(1)
        l2.shift(DOWN * 0.7)
        self.play(Create(curva), FadeIn(l2), run_time=2)
        self.wait(0.6)

        # La distancia entre las dos curvas al crecer N
        n = ValueTracker(4)
        hueco = always_redraw(lambda: DashedLine(ejes.c2p(n.get_value(), np.sqrt(n.get_value())),
                                                 ejes.c2p(n.get_value(), n.get_value()), color=AMARILLO, stroke_width=4))
        p1 = always_redraw(lambda: Dot(ejes.c2p(n.get_value(), n.get_value()), color=ROJO, radius=0.09))
        p2 = always_redraw(lambda: Dot(ejes.c2p(n.get_value(), np.sqrt(n.get_value())), color=AZUL, radius=0.09))
        self.play(FadeIn(hueco), FadeIn(p1), FadeIn(p2))
        self.play(n.animate.set_value(100), run_time=3)
        cien = MathTex(r"N=100:\ ", r"100", r"\ \text{ frente a }\ ", r"\sqrt{100}=10", font_size=38).move_to([3.95, -1.9, 0])
        cien[1].set_color(ROJO)
        cien[3].set_color(AZUL)
        self.play(FadeIn(cien))
        self.wait(1.8)

        # Números concretos
        self.play(*[FadeOut(m) for m in (cien, hueco, p1, p2, mejor)],
                  l1.animate.scale(0.62).move_to([3.3, 2.3, 0]), l2.animate.scale(0.62).move_to([5.8, 2.3, 0]))
        filas = VGroup()
        datos = (("8", "7", "2"), (r"1\,024", r"1\,023", "25"), (r"1\,048\,576", r"1\,048\,575", "804"))
        sub = VGroup(*[texto(t, 22, GRIS).move_to([x, 1.5, 0]) for t, x in
                       (("bóvedas", 1.0), ("peor caso", 3.3), ("consultas", 5.8))])
        self.play(FadeIn(sub))
        for i, fila in enumerate(datos):
            f = VGroup(*[MathTex(t, font_size=40, color=c).move_to([x, 0.8 - 0.85 * i, 0])
                         for t, x, c in zip(fila, (1.0, 3.3, 5.8), (BLANCO, ROJO, AZUL))])
            filas.add(f)
            self.play(FadeIn(f, shift=UP * 0.15), run_time=0.7)
            self.wait(0.5)
        fin = texto("¿cómo se logra eso?", 32, AMARILLO).move_to([3.6, -2.2, 0])
        self.play(FadeIn(fin))
        self.wait(2)


class E04_Oraculo(Scene):
    """El sensor como función f: entra una bóveda, sale 0 o 1."""

    def construct(self):
        self.add(titulo("El sensor es un oráculo"))
        caja = RoundedRectangle(corner_radius=0.2, width=3, height=2.2, color=AZUL, stroke_width=5,
                                fill_color="#05070a", fill_opacity=1).shift(UP * 0.9)
        f = MathTex("f", font_size=100, color=AZUL).move_to(caja)
        flechas = VGroup(Arrow(LEFT * 3.6, LEFT * 1.55, buff=0, color=GRIS),
                         Arrow(RIGHT * 1.55, RIGHT * 3.6, buff=0, color=GRIS)).shift(UP * 0.9)
        self.play(FadeIn(caja), Write(f), GrowArrow(flechas[0]), GrowArrow(flechas[1]))
        rotulos = VGroup(texto("pregunto por una bóveda", 24, GRIS).move_to([-5, 2.5, 0]),
                         texto("respuesta", 24, GRIS).move_to([5.3, 2.5, 0]))
        self.play(FadeIn(rotulos))
        salida = None
        for x in ("010", "111", "101"):
            b = boveda(x).move_to([-4.8, 0.9, 0])
            self.play(FadeIn(b, shift=RIGHT * 0.3), *([FadeOut(salida)] if salida else []), run_time=0.5)
            self.play(b.animate.move_to(caja).scale(0.2).set_opacity(0), Indicate(f, color=BLANCO), run_time=0.9)
            self.remove(b)
            si = x == "101"
            salida = VGroup(MathTex(r"f(\mathtt{" + x + "})=" + ("1" if si else "0"), font_size=60, color=VERDE if si else ROJO),
                            texto("es la gema" if si else "no es", 26, VERDE if si else ROJO)).arrange(DOWN, buff=0.2)
            salida.move_to([5.3, 0.75, 0])
            self.play(FadeIn(salida, shift=RIGHT * 0.4), run_time=0.5)
            self.wait(0.7)
        regla = MathTex(r"f(x)=\begin{cases}1 & \text{si } x=w\\ 0 & \text{si } x\neq w\end{cases}", font_size=50)
        quien = MathTex(r"w:\ \text{la b\'oveda de la gema}", font_size=38, color=AMARILLO)
        VGroup(regla, quien).arrange(RIGHT, buff=1.2).move_to([0, -1.45, 0])
        self.play(Write(regla), FadeIn(quien))
        self.wait(1)
        nota = VGroup(texto("Puedo preguntar, pero no mirar adentro.", 30),
                      texto("El costo es el número de preguntas (consultas).", 30, AZUL)).arrange(DOWN, buff=0.15)
        nota.move_to([0, -3.15, 0])
        self.play(FadeIn(nota, shift=UP * 0.2))
        self.wait(2)


class E05_Circuito(Scene):
    """El circuito completo de Grover y qué hace cada parte."""

    def construct(self):
        self.add(titulo("El circuito de Grover"))
        ys = [1.5, 0.7, -0.1, -1.1]                  # tres cables para la bóveda y uno para la respuesta
        cables = VGroup(*[Line([-5.7, y, 0], [5.3, y, 0], color=GRIS, stroke_width=3) for y in ys])
        ceros = VGroup(*[MathTex(r"|0\rangle", font_size=36).move_to([-6.25, y, 0]) for y in ys])

        def puerta(letra, x, y, color=BLANCO):
            c = Square(0.6, color=color, stroke_width=3, fill_color=FONDO, fill_opacity=1)
            return VGroup(c, MathTex(letra, font_size=34, color=color)).move_to([x, y, 0])

        def bloque(tex, x, ancho, ini, fin, color, tam=46):
            c = RoundedRectangle(corner_radius=0.1, width=ancho, height=ys[ini] - ys[fin] + 0.8, color=color,
                                 stroke_width=4, fill_color=FONDO, fill_opacity=1).move_to([x, (ys[ini] + ys[fin]) / 2, 0])
            m = MathTex(tex, font_size=tam, color=color).move_to(c)
            if m.width > ancho - 0.25:
                m.scale_to_fit_width(ancho - 0.25)
            return VGroup(c, m)

        def medidor(x, y):
            c = Square(0.6, color=BLANCO, stroke_width=3, fill_color=FONDO, fill_opacity=1)
            arco = Arc(radius=0.18, start_angle=0, angle=PI, color=BLANCO, stroke_width=3).shift(DOWN * 0.1)
            aguja = Line(DOWN * 0.1, UP * 0.17 + RIGHT * 0.15, color=BLANCO, stroke_width=3)
            return VGroup(c, arco, aguja).move_to([x, y, 0])

        def rotulo(t, x, y, color=BLANCO, tam=24):
            r = texto(t, tam, color)
            return VGroup(BackgroundRectangle(r, color=FONDO, fill_opacity=1, buff=0.08), r).move_to([x, y, 0])

        hs = VGroup(*[puerta("H", -4.4, y) for y in ys[:3]])
        resp = VGroup(puerta("X", -5.1, ys[3]), puerta("H", -4.4, ys[3]))
        uf = bloque("U_f", -2.7, 1.3, 0, 3, AZUL)
        d = bloque("D", 0.6, 1.3, 0, 2, VERDE)
        med = VGroup(*[medidor(4.5, y) for y in ys[:3]])

        # Qué guarda cada cable
        que = VGroup(rotulo("la bóveda x: 3 qubits", 0, ys[1]), rotulo("la respuesta: 1 qubit", 0, ys[3]))
        self.play(Create(cables), FadeIn(ceros))
        self.play(FadeIn(que))
        self.wait(1.5)
        self.play(FadeOut(que))

        # Todo el circuito de una vez
        frase = texto("Este es todo el algoritmo. Ahora, parte por parte.", 30).move_to([0, -3.25, 0])
        self.play(LaggedStart(FadeIn(resp), FadeIn(hs), FadeIn(uf), FadeIn(d), FadeIn(med), lag_ratio=0.35), run_time=2.5)
        self.play(FadeIn(frase))
        self.wait(1.5)

        def paso(grupo, t, color, nombre=None, sub=None, x=0, espera=2.0):
            nonlocal frase
            marco = SurroundingRectangle(grupo, color=AMARILLO, buff=0.12, stroke_width=4)
            nueva = texto(t, 30, color).move_to([0, -3.25, 0])
            self.play(Create(marco), FadeOut(frase), FadeIn(nueva), run_time=0.8)
            frase = nueva
            self.wait(espera)
            fijos = [] if nombre is None else [FadeIn(VGroup(texto(nombre, 24, color).move_to([x, -1.95, 0]),
                                                             texto(sub, 21, GRIS).move_to([x, -2.33, 0])))]
            self.play(FadeOut(marco), *fijos, run_time=0.6)

        paso(hs, "H en cada qubit: las 8 bóvedas quedan con la misma amplitud", BLANCO, "superposición", "todas iguales", -4.9)
        paso(resp, "X y H: el qubit de respuesta queda en el estado menos", BLANCO, espera=1.5)
        paso(uf, "El oráculo marca la gema con un signo menos: 1 consulta", AZUL, "oráculo", "marca la gema", -2.7)
        paso(d, "El difusor refleja las amplitudes respecto al promedio", VERDE, "difusor", "hace crecer la gema", 0.6)

        # El difusor por dentro
        dentro = VGroup(VGroup(*[puerta("H", -1.2, y, VERDE) for y in ys[:3]]),
                        bloque(r"2|000\rangle\langle 000|-I", 0.6, 2.3, 0, 2, VERDE, 30),
                        VGroup(*[puerta("H", 2.4, y, VERDE) for y in ys[:3]]))
        nueva = texto("Por dentro: H, cambiar el signo de todo menos 000, y H otra vez", 30, VERDE).move_to([0, -3.25, 0])
        self.play(FadeOut(d), FadeIn(dentro[1]), FadeIn(dentro[0], shift=LEFT * 0.4), FadeIn(dentro[2], shift=RIGHT * 0.4),
                  FadeOut(frase), FadeIn(nueva))
        frase = nueva
        self.wait(2.5)

        # Una iteración y cuántas veces se repite
        llave = Brace(Line([-3.35, 2.0, 0], [2.7, 2.0, 0]), UP, color=AMARILLO, buff=0)
        veces = VGroup(texto("una iteración: se repite k veces", 26, AMARILLO),
                       texto("(con 8 bóvedas, k = 2)", 22, GRIS)).arrange(RIGHT, buff=0.25).next_to(llave, UP, buff=0.08)
        nueva = texto("Oráculo y difusor forman una iteración, con una consulta cada vez", 30, AMARILLO).move_to([0, -3.25, 0])
        self.play(GrowFromCenter(llave), FadeIn(veces), FadeOut(frase), FadeIn(nueva))
        frase = nueva
        self.wait(2.5)

        paso(med, "Al medir, sale la bóveda de la gema con probabilidad alta", BLANCO, "medir", "una sola bóveda", 4.5, espera=1.2)
        sale = VGroup(MathTex(r"\mathtt{101}", font_size=44, color=AMARILLO),
                      MathTex(r"94{,}5\,\%", font_size=32, color=AMARILLO)).arrange(DOWN, buff=0.15).move_to([6.2, ys[1], 0])
        self.play(FadeIn(sale, shift=RIGHT * 0.2))
        self.wait(2.5)


class E06_Kets(Scene):
    """De la bóveda 5 a la cadena 101, al ket y a la lista de casillas."""

    def construct(self):
        self.add(titulo("De una bóveda a un estado cuántico"))
        y = 1.0
        b = boveda("bóveda 5", 1.4).move_to([-5.5, y - 0.15, 0])
        cad = MathTex(r"\mathtt{101}", font_size=70, color=AZUL).move_to([-2.9, y, 0])
        ket = MathTex(r"\ket{1}\otimes\ket{0}\otimes\ket{1}".replace(r"\ket{1}", r"|1\rangle").replace(r"\ket{0}", r"|0\rangle"),
                      font_size=54).move_to([0.7, y, 0])
        bajo = [texto("en la historia", 24, GRIS).move_to([-5.5, -0.75, 0]),
                texto("clásico", 24, GRIS).move_to([-2.9, -0.75, 0]),
                texto("cuántico", 24, GRIS).move_to([0.7, -0.75, 0])]
        f1 = Arrow([-4.6, y, 0], [-3.75, y, 0], buff=0, color=GRIS)
        f2 = Arrow([-2.1, y, 0], [-1.25, y, 0], buff=0, color=GRIS)
        self.play(FadeIn(b), FadeIn(bajo[0]))
        self.wait(0.6)
        self.play(GrowArrow(f1), FadeIn(cad, shift=RIGHT * 0.3), FadeIn(bajo[1]))
        self.wait(0.6)
        self.play(GrowArrow(f2), TransformFromCopy(cad, ket), FadeIn(bajo[2]))
        self.wait(1)
        corto = MathTex(r"|101\rangle", font_size=66, color=AMARILLO).move_to([0.7, y, 0])
        self.play(ReplacementTransform(ket, corto))

        # Lista de casillas: una por cadena de bits
        alto = 0.66
        filas, valores = VGroup(), []
        for i in range(8):
            c = Rectangle(width=1.5, height=alto, color=GRIS, stroke_width=2).move_to([5.3, 2.35 - i * alto, 0])
            e = MathTex(r"\mathtt{" + format(i, "03b") + "}", font_size=34, color=GRIS).next_to(c, LEFT, buff=0.2)
            v = MathTex("1" if i == 5 else "0", font_size=38, color=AMARILLO if i == 5 else GRIS).move_to(c)
            if i == 5:
                c.set_fill(AMARILLO, 0.2)
                e.set_color(AMARILLO)
            filas.add(VGroup(c, e))
            valores.append(v)
        f3 = Arrow([1.7, y, 0], [3.2, y, 0], buff=0, color=GRIS)
        self.play(GrowArrow(f3), LaggedStart(*[FadeIn(x) for x in filas], lag_ratio=0.06))
        self.play(LaggedStart(*[FadeIn(v) for v in valores], lag_ratio=0.06))
        nota = texto("una casilla por bóveda: un 1 en la suya, 0 en las demás", 27).move_to([-2.2, -1.75, 0])
        self.play(FadeIn(nota))
        self.wait(2)

        # Superposición: cada casilla guarda una amplitud
        nuevos = [MathTex(rf"\alpha_{{{i}}}", font_size=38, color=AZUL).move_to(filas[i][0]) for i in range(8)]
        suma = MathTex(r"|\psi\rangle=\alpha_0|000\rangle+\alpha_1|001\rangle+\cdots+\alpha_7|111\rangle",
                       font_size=40, color=AZUL).move_to([-2.2, -1.75, 0])
        prob = VGroup(MathTex(r"\alpha_x:\ \text{la \textbf{amplitud} de la b\'oveda } x", font_size=40, color=AZUL),
                      MathTex(r"\text{regla de Born:}\quad P(x)=|\alpha_x|^2", font_size=42, color=AMARILLO))
        prob.arrange(DOWN, buff=0.28).move_to([-2.2, -2.95, 0])
        psi = MathTex(r"|\psi\rangle", font_size=66, color=AZUL).move_to(corto)
        mezcla = VGroup(texto("una combinación de", 32, AZUL), texto("todas las bóvedas", 32, AZUL))
        mezcla.arrange(DOWN, buff=0.15).move_to([-3.3, y, 0])
        self.play(FadeOut(nota), *[FadeOut(m) for m in (b, cad, f1, f2, *bajo)], run_time=0.6)
        self.play(ReplacementTransform(corto, psi), FadeIn(mezcla), filas[5][0].animate.set_fill(opacity=0), filas[5][1].animate.set_color(GRIS),
                  *[ReplacementTransform(v, n) for v, n in zip(valores, nuevos)], Write(suma), run_time=1.5)
        self.play(FadeIn(prob[0]))
        self.wait(1)
        self.play(FadeIn(prob[1]))
        self.wait(2)


class E07_ReglaDeBorn(Scene):
    """Qué son las amplitudes y por qué la probabilidad es su cuadrado."""

    def construct(self):
        self.add(titulo("¿Qué son esos alfa? La regla de Born"))

        # 1. Dos bóvedas: las amplitudes pueden ser negativas, las probabilidades no
        estado = MathTex(r"|\psi\rangle=", r"0{,}6", r"\,|0\rangle", r"-\,0{,}8", r"\,|1\rangle", font_size=56)
        estado[1].set_color(AZUL)
        estado[3].set_color(ROJO)
        estado.move_to([0, 2.25, 0])
        ejemplo = texto("un ejemplo con solo dos bóvedas", 24, GRIS).next_to(estado, DOWN, buff=0.18)
        self.play(Write(estado), FadeIn(ejemplo))
        self.wait(0.8)

        y0, u = -0.6, 1.5                           # línea de cero y alto de una unidad
        ejes = VGroup(Line([-5.6, y0, 0], [-1.6, y0, 0], color=GRIS, stroke_width=2),
                      Line([1.6, y0, 0], [5.6, y0, 0], color=GRIS, stroke_width=2))
        rotulos = VGroup(texto("amplitudes", 28, BLANCO).move_to([-3.6, 1.2, 0]),
                         texto("probabilidades", 28, BLANCO).move_to([3.6, 1.2, 0]))

        def barra(x, v, color):
            return Rectangle(width=0.95, height=abs(v) * u, stroke_width=0, fill_color=color,
                             fill_opacity=0.9).move_to([x, y0 + v * u / 2, 0])

        a = VGroup(barra(-4.5, 0.6, AZUL), barra(-2.7, -0.8, ROJO))
        va = VGroup(MathTex("0{,}6", font_size=36, color=AZUL).next_to(a[0], RIGHT, buff=0.12),
                    MathTex("-0{,}8", font_size=36, color=ROJO).next_to(a[1], RIGHT, buff=0.12))
        na = VGroup(MathTex(r"|0\rangle", font_size=32, color=GRIS).move_to([-4.5, y0 - 0.3, 0]),
                    MathTex(r"|1\rangle", font_size=32, color=GRIS).move_to([-2.7, y0 + 0.3, 0]))
        self.play(Create(ejes[0]), FadeIn(rotulos[0]), FadeIn(na))
        self.play(GrowFromEdge(a[0], DOWN), GrowFromEdge(a[1], UP), FadeIn(va))
        duda = texto("¿una probabilidad de −0,8? no existe", 26, ROJO).move_to([-3.4, -2.3, 0])
        self.play(FadeIn(duda))
        self.wait(1.2)

        b = VGroup(barra(2.7, 0.36, AZUL), barra(4.5, 0.64, ROJO))
        vb = VGroup(MathTex("0{,}6^2=0{,}36", font_size=32, color=AZUL).next_to(b[0], UP, buff=0.1),
                    MathTex("(-0{,}8)^2=0{,}64", font_size=32, color=ROJO).next_to(b[1], UP, buff=0.1))
        nb = VGroup(MathTex(r"|0\rangle", font_size=32, color=GRIS).move_to([2.7, y0 - 0.3, 0]),
                    MathTex(r"|1\rangle", font_size=32, color=GRIS).move_to([4.5, y0 - 0.3, 0]))
        flecha = Arrow([-1.2, y0, 0], [1.2, y0, 0], buff=0, color=AMARILLO)
        cuad = texto("al cuadrado", 26, AMARILLO).next_to(flecha, UP, buff=0.1)
        self.play(GrowArrow(flecha), FadeIn(cuad), Create(ejes[1]), FadeIn(rotulos[1]), FadeIn(nb))
        self.play(TransformFromCopy(a, b), FadeIn(vb), run_time=1.3)
        suma = MathTex(r"0{,}36+0{,}64=1", font_size=40, color=VERDE).move_to([3.6, -1.65, 0])
        suma_ok = texto("sin negativos y suman 1", 26, VERDE).move_to([3.6, -2.3, 0])
        self.play(Write(suma), FadeIn(suma_ok))
        self.wait(0.8)
        regla = MathTex(r"\text{regla de Born:}\quad P(x)=|\alpha_x|^2", font_size=50, color=AMARILLO)
        caja = SurroundingRectangle(regla, color=AMARILLO, buff=0.18, corner_radius=0.1)
        grupo = VGroup(regla, caja).move_to([0, -3.3, 0])
        self.play(Write(regla), Create(caja))
        self.wait(2)

        # 2. Las ocho bóvedas con la misma amplitud
        self.play(*[FadeOut(m) for m in (estado, ejemplo, ejes, rotulos, a, va, na, duda, b, vb, nb,
                                         flecha, cuad, suma, suma_ok)],
                  grupo.animate.move_to([0, 2.3, 0]))
        xs = [-5.25 + 1.5 * i for i in range(8)]
        eje = Line([-6.3, -0.6, 0], [6.3, -0.6, 0], color=GRIS, stroke_width=2)
        barras = VGroup(*[Rectangle(width=0.9, height=1.2, stroke_width=0, fill_color=AZUL, fill_opacity=0.9)
                          .move_to([x, 0, 0]) for x in xs])
        nombres = VGroup(*[MathTex(r"\mathtt{" + format(i, "03b") + "}", font_size=32, color=GRIS)
                           .move_to([x, -0.9, 0]) for i, x in enumerate(xs)])
        raiz = VGroup(*[MathTex(r"\tfrac{1}{\sqrt8}", font_size=46, color=FONDO).move_to([x, 0, 0]) for x in xs])
        octavo = VGroup(*[MathTex(r"\tfrac18", font_size=48, color=AMARILLO).move_to([x, 0.25, 0]) for x in xs])
        bajas = VGroup(*[Rectangle(width=0.9, height=1.2 / np.sqrt(8), stroke_width=0, fill_color=AMARILLO, fill_opacity=0.9)
                         .move_to([x, -0.6 + 0.6 / np.sqrt(8), 0]) for x in xs])       # misma escala: 1/8 frente a 1/√8
        raiz.set_z_index(3)
        octavo.set_z_index(3)
        pie = texto("al principio, las 8 bóvedas tienen la misma amplitud", 30).move_to([0, -1.75, 0])
        self.play(Create(eje), FadeIn(nombres), LaggedStart(*[GrowFromEdge(m, DOWN) for m in barras], lag_ratio=0.06))
        self.play(FadeIn(raiz), FadeIn(pie))
        self.wait(1.2)
        cuenta = MathTex(r"P(x)=\left(\tfrac{1}{\sqrt8}\right)^2=\tfrac18", r"\qquad 8\cdot\tfrac18=1",
                         font_size=48).move_to([0, -2.7, 0])
        cuenta[1].set_color(VERDE)
        self.play(Write(cuenta[0]), ReplacementTransform(raiz, octavo), Transform(barras, bajas), run_time=1.4)
        self.play(FadeIn(cuenta[1]))
        fin = texto("cada bóveda, no solo la de la gema, sale con probabilidad 1/8", 28, AMARILLO).move_to([0, -3.55, 0])
        self.play(FadeIn(fin, shift=UP * 0.2))
        self.wait(2)


class E08_PuertaUf(Scene):
    """La compuerta U_f: deja x igual y escribe la respuesta del oráculo en el segundo registro."""

    def construct(self):
        self.add(titulo("La compuerta que usa el oráculo"))
        yx, yy = 1.75, 0.35                          # alturas de los dos cables
        caja = RoundedRectangle(corner_radius=0.15, width=2.6, height=2.5, color=AZUL, stroke_width=5,
                                fill_color="#05070a", fill_opacity=1).move_to([0, (yx + yy) / 2, 0]).set_z_index(3)
        uf = MathTex("U_f", font_size=84, color=AZUL).move_to(caja).set_z_index(4)
        cables = VGroup(*[Line([-4.2, y, 0], [4.2, y, 0], color=GRIS, stroke_width=3) for y in (yx, yy)])

        def ket(t, x, y, color=BLANCO, tam=52):
            k = MathTex(r"|" + t + r"\rangle", font_size=tam, color=color)
            fondo = BackgroundRectangle(k, color=FONDO, fill_opacity=1, buff=0.08)   # para que el cable no lo tache
            return VGroup(fondo, k).move_to([x, y, 0])

        ent = VGroup(ket("x", -5.0, yx), ket("y", -5.0, yy))
        sal = VGroup(ket("x", 4.95, yx), ket(r"y\oplus f(x)", 5.6, yy, AMARILLO))
        notas = VGroup(texto("la bóveda", 22, GRIS).next_to(ent[0], UP, buff=0.15),
                       texto("la respuesta", 22, GRIS).next_to(ent[1], DOWN, buff=0.15),
                       texto("queda igual", 22, GRIS).next_to(sal[0], UP, buff=0.15),
                       texto("se le suma f(x)", 22, AMARILLO).next_to(sal[1], DOWN, buff=0.15))
        self.play(Create(cables), FadeIn(caja), Write(uf))
        self.play(FadeIn(ent), FadeIn(notas[:2]))
        self.wait(0.8)
        self.play(TransformFromCopy(ent[0], sal[0]), FadeIn(notas[2]), run_time=1.2)
        self.play(TransformFromCopy(ent[1], sal[1]), FadeIn(notas[3]), run_time=1.2)
        formula = MathTex(r"U_f\,|x\rangle|y\rangle=|x\rangle", r"|y\oplus f(x)\rangle", font_size=52).move_to([0, -1.35, 0])
        formula[1].set_color(AMARILLO)
        self.play(Write(formula))
        self.wait(0.8)
        quien = MathTex(r"f(x)=\begin{cases}1 & \text{si es la b\'oveda de la gema}\\ 0 & \text{si no}\end{cases}",
                        font_size=38).move_to([-3.6, -2.75, 0])
        suma = VGroup(MathTex(r"y\oplus 0=y", r"\quad\text{(queda igual)}", font_size=40),
                      MathTex(r"y\oplus 1=\text{el otro bit}", r"\quad\text{(se voltea)}", font_size=40))
        suma.arrange(DOWN, buff=0.25, aligned_edge=LEFT).scale(0.95).move_to([3.9, -2.75, 0])
        for m in suma:
            m[1].set_color(GRIS)
        self.play(FadeIn(quien))
        self.play(FadeIn(suma))
        self.wait(2)

        # Ejemplos con la gema en 101
        self.play(FadeOut(quien), FadeOut(suma), FadeOut(ent), FadeOut(sal), FadeOut(notas))
        gema_en = VGroup(gema(0.2), texto("la gema está en 101", 28, AMARILLO)).arrange(RIGHT, buff=0.2).move_to([0, -2.2, 0])
        self.play(FadeIn(gema_en))
        for x, y in (("010", 0), ("101", 0), ("101", 1)):
            si = x == "101"
            z = y ^ int(si)
            color = VERDE if si else BLANCO
            kx, ky = ket(r"\mathtt{" + x + "}", -5.0, yx), ket(str(y), -5.0, yy)
            self.play(FadeIn(kx), FadeIn(ky), run_time=0.5)
            self.wait(0.3)
            self.play(kx.animate.move_to([0, yx, 0]), ky.animate.move_to([0, yy, 0]), run_time=0.8)
            valor = MathTex(r"f(\mathtt{" + x + "})=" + str(int(si)), font_size=44, color=color).move_to(caja).set_z_index(4)
            self.play(FadeOut(uf), FadeIn(valor), run_time=0.4)
            cuenta = MathTex(rf"{y}\oplus {int(si)}={z}", r"\quad\text{(se voltea)}" if si else r"\quad\text{(queda igual)}",
                             font_size=44, color=color).move_to([0, -3.1, 0])
            self.play(FadeIn(cuenta), run_time=0.5)
            self.wait(0.6)
            sy = ket(str(z), 0, yy, color)
            self.remove(ky)
            self.play(kx.animate.move_to([5.0, yx, 0]), sy.animate.move_to([5.0, yy, 0]), run_time=0.8)
            self.wait(1)
            self.play(FadeOut(kx), FadeOut(sy), FadeOut(cuenta), FadeOut(valor), FadeIn(uf), run_time=0.5)

        # Una aplicación = una consulta, aunque entre una superposición
        conteo = VGroup(texto("consultas:", 34), Integer(0, font_size=54, color=AZUL)).arrange(RIGHT, buff=0.25)
        conteo.move_to([0, -2.3, 0])
        todas = MathTex(r"\tfrac{1}{\sqrt8}\sum_x |x\rangle", font_size=42).move_to([-5.35, yx, 0])
        cero = ket("0", -5.0, yy)
        self.play(FadeOut(formula), FadeOut(gema_en))
        self.play(FadeIn(todas), FadeIn(cero), FadeIn(conteo))
        entran = texto("entran las 8 bóvedas a la vez", 30).move_to([0, -1.4, 0])
        self.play(FadeIn(entran))
        self.wait(0.8)
        salida = MathTex(r"\tfrac{1}{\sqrt8}\sum_x |x\rangle|f(x)\rangle", font_size=42, color=AMARILLO)
        salida.move_to([5.05, (yx + yy) / 2, 0])
        conteo[1].generate_target()
        self.play(Indicate(uf, color=BLANCO), caja.animate.set_stroke(AMARILLO), run_time=0.8)
        conteo[1].set_value(1)
        self.play(cables[0].animate.put_start_and_end_on([-4.2, yx, 0], [3.2, yx, 0]),
                  cables[1].animate.put_start_and_end_on([-4.2, yy, 0], [3.2, yy, 0]),
                  FadeIn(salida, shift=RIGHT * 0.3), Indicate(conteo[1], color=AMARILLO), caja.animate.set_stroke(AZUL))
        fin = VGroup(texto("usar la compuerta una vez es una consulta", 30, AZUL),
                     texto("pero al medir solo sale una bóveda, al azar", 28, GRIS)).arrange(DOWN, buff=0.15)
        fin.move_to([0, -3.3, 0])
        self.play(FadeIn(fin[0]))
        self.wait(1)
        self.play(FadeIn(fin[1]))
        self.wait(2)


class E09_SignoMenos(Scene):
    """Con la respuesta en |->, el volteo de U_f se vuelve un signo menos."""

    def construct(self):
        self.add(titulo("De voltear un bit a cambiar un signo"))
        # 1. Voltear |-> le pone un signo menos
        dfn = MathTex(r"|-\rangle", "=", r"\tfrac{1}{\sqrt2}\big(", r"|0\rangle", "-", r"|1\rangle", r"\big)", font_size=56)
        dfn.move_to([0, 2.2, 0])
        dfn[3].set_color(AZUL)
        dfn[5].set_color(AMARILLO)
        self.play(Write(dfn))
        self.wait(0.8)
        volt = MathTex(r"\text{se voltea: }", r"\tfrac{1}{\sqrt2}\big(", r"|1\rangle", "-", r"|0\rangle", r"\big)", font_size=56)
        volt.move_to([0, 0.9, 0])
        volt[2].set_color(AMARILLO)
        volt[4].set_color(AZUL)
        self.play(FadeIn(volt[0]), FadeIn(volt[1]), FadeIn(volt[3]), FadeIn(volt[5]))
        self.play(TransformFromCopy(dfn[3], volt[4], path_arc=PI / 3), TransformFromCopy(dfn[5], volt[2], path_arc=-PI / 3),
                  run_time=1.5)
        self.wait(0.6)
        igual = MathTex(r"=\ -\tfrac{1}{\sqrt2}\big(", r"|0\rangle", "-", r"|1\rangle", r"\big)", r"\ =\ ", r"-|-\rangle", font_size=56)
        igual.move_to([0.6, -0.4, 0])
        igual[1].set_color(AZUL)
        igual[3].set_color(AMARILLO)
        igual[6].set_color(ROJO)
        self.play(Write(igual), run_time=1.6)
        nota = texto("es el mismo estado, con un menos adelante", 30, ROJO).move_to([0, -1.6, 0])
        self.play(FadeIn(nota))
        self.wait(2)
        self.play(*[FadeOut(m) for m in (dfn, volt, igual, nota)])

        # 2. Dentro de U_f
        yx, yy = 1.95, 0.75
        cables = VGroup(*[Line([-3.2, y, 0], [3.2, y, 0], color=GRIS, stroke_width=3) for y in (yx, yy)])
        caja = RoundedRectangle(corner_radius=0.15, width=2.2, height=2.1, color=AZUL, stroke_width=5,
                                fill_color="#05070a", fill_opacity=1).move_to([0, (yx + yy) / 2, 0])
        uf = MathTex("U_f", font_size=76, color=AZUL).move_to(caja)
        ent = VGroup(MathTex(r"|x\rangle", font_size=52).move_to([-3.9, yx, 0]),
                     MathTex(r"|-\rangle", font_size=52).move_to([-3.9, yy, 0]))
        sal = VGroup(MathTex(r"(-1)^{f(x)}", r"|x\rangle", font_size=52).move_to([4.7, yx, 0]),
                     MathTex(r"|-\rangle", font_size=52).move_to([3.9, yy, 0]))
        sal[0][0].set_color(ROJO)
        self.play(Create(cables), FadeIn(caja), FadeIn(uf), FadeIn(ent))
        self.wait(0.6)
        casos = VGroup(MathTex(r"\text{vac\'ia, } f(x)=0:", r"\quad \text{no se voltea}", r"\quad |x\rangle|-\rangle", font_size=42),
                       MathTex(r"\text{gema, } f(w)=1:", r"\quad \text{se voltea}", r"\quad -|w\rangle|-\rangle", font_size=42))
        casos[0].set_color(AZUL)
        casos[1].set_color(ROJO)
        casos.arrange(DOWN, buff=0.3, aligned_edge=LEFT).move_to([0, -1.25, 0])
        self.play(FadeIn(casos[0]))
        self.wait(1)
        self.play(FadeIn(casos[1]))
        self.wait(1)
        self.play(FadeIn(sal[1]), Write(sal[0]))
        junto = texto("una sola fórmula para los dos casos", 24, GRIS).move_to([0, -2.4, 0])
        formula = MathTex(r"U_f\,|x\rangle|-\rangle=", r"(-1)^{f(x)}", r"|x\rangle|-\rangle", font_size=54).move_to([0, -3.15, 0])
        formula[1].set_color(ROJO)
        self.play(FadeIn(junto), Write(formula))
        self.wait(2)


class E10_OraculoDeFase(Scene):
    """El oráculo de fase: marca la gema cambiándole el signo a su amplitud."""

    def construct(self):
        self.add(titulo("El oráculo de fase: marcar con un signo"))
        base, alto = 0.55, 1.35
        xs = [-5.25 + 1.5 * i for i in range(8)]
        eje = Line([-6.3, base, 0], [6.3, base, 0], color=GRIS, stroke_width=2)

        def barra(i, signo=1, color=AZUL):
            r = Rectangle(width=0.9, height=alto, stroke_width=0, fill_color=color, fill_opacity=0.9)
            return r.move_to([xs[i], base + signo * alto / 2, 0])

        barras = VGroup(*[barra(i) for i in range(8)])
        nombres = VGroup(*[MathTex(r"\mathtt{" + format(i, "03b") + "}", font_size=32, color=GRIS)
                           .move_to([xs[i], base - 0.3, 0]) for i in range(8)])
        amp = MathTex(r"\text{todas las amplitudes valen } \tfrac{1}{\sqrt 8}", font_size=38).move_to([0, 2.5, 0])
        self.play(Create(eje), LaggedStart(*[GrowFromEdge(b, DOWN) for b in barras], lag_ratio=0.06), FadeIn(nombres))
        self.play(FadeIn(amp))
        self.wait(1)

        formula = MathTex(r"O_f|x\rangle", "=", r"(-1)^{f(x)}", r"|x\rangle", font_size=56).move_to([0, -1.5, 0])
        self.play(Write(formula))
        self.play(formula[2].animate.set_color(AMARILLO))
        self.wait(0.8)
        vacia = MathTex(r"\text{vac\'ia: } f(x)=0 \;\Rightarrow\; (-1)^0=+1\quad\text{(queda igual)}", font_size=38, color=AZUL)
        marca = MathTex(r"\text{gema: } f(w)=1 \;\Rightarrow\; (-1)^1=-1\quad\text{(cambia de signo)}", font_size=38, color=ROJO)
        VGroup(vacia, marca).arrange(DOWN, buff=0.25, aligned_edge=LEFT).move_to([0, -2.75, 0])
        self.play(FadeIn(vacia), LaggedStart(*[Indicate(barras[i], color=BLANCO, scale_factor=1.05)
                                               for i in range(8) if i != 5], lag_ratio=0.1))
        self.wait(0.8)
        self.play(FadeIn(marca), barras[5].animate.set_fill(AMARILLO), nombres[5].animate.set_color(AMARILLO))
        self.play(Transform(barras[5], barra(5, -1, ROJO)),
                  nombres[5].animate.move_to([xs[5], base + 0.3, 0]), FadeOut(amp), run_time=1.5)
        self.wait(1.5)

        self.play(FadeOut(vacia), FadeOut(marca))
        prob = MathTex(r"\left(\tfrac{1}{\sqrt 8}\right)^2=\tfrac18", r"\qquad", r"\left(-\tfrac{1}{\sqrt 8}\right)^2=\tfrac18",
                       font_size=44).move_to([0, -2.6, 0])
        prob[0].set_color(AZUL)
        prob[2].set_color(ROJO)
        self.play(FadeIn(prob))
        fin = texto("La gema ya está marcada, pero al medir todavía no se nota.", 30).move_to([0, -3.5, 0])
        self.play(FadeIn(fin, shift=UP * 0.2))
        self.wait(2)


class E11_Difusor(Scene):
    """Dos iteraciones de Grover con 8 bóvedas: marcar y reflejar respecto al promedio."""

    def construct(self):
        self.add(titulo("El difusor: reflejar respecto al promedio"))
        base, u, g = -0.75, 0.88, 5                   # línea de cero, alto de 1/raíz de 8 y bóveda de la gema
        xs = [-5.75 + 1.1 * i for i in range(8)]
        eje = Line([-6.4, base, 0], [2.6, base, 0], color=GRIS, stroke_width=2)
        a = np.ones(8)

        def barra(i, v):
            color = (ROJO if v < 0 else AMARILLO) if i == g else AZUL
            return Rectangle(width=0.8, height=max(abs(v) * u, 0.01), stroke_width=0, fill_color=color,
                             fill_opacity=0.9).move_to([xs[i], base + v * u / 2, 0])

        barras = VGroup(*[barra(i, 1) for i in range(8)])
        nombres = VGroup(*[MathTex(r"\mathtt{" + format(i, "03b") + "}", font_size=30, color=AMARILLO if i == g else GRIS)
                           .move_to([xs[i], -3.25, 0]) for i in range(8)])
        unidad = MathTex(r"\text{amplitudes medidas en } \tfrac{1}{\sqrt8}", font_size=30, color=GRIS).move_to([-4.6, 2.45, 0])

        # Panel de la derecha
        cons = VGroup(texto("consultas", 26, GRIS), Integer(0, font_size=56, color=AZUL)).arrange(DOWN, buff=0.15).move_to([5.4, 2.0, 0])
        rot = texto("medir la gema", 26, GRIS).move_to([5.4, 0.65, 0])
        prob = MathTex(r"12{,}5\,\%", font_size=52, color=AMARILLO).move_to([5.4, 0.1, 0])
        self.play(Create(eje), FadeIn(barras), FadeIn(nombres), FadeIn(unidad), FadeIn(cons), FadeIn(rot), FadeIn(prob))
        self.wait(0.8)

        aviso = None
        for it in (1, 2):
            quitar = [FadeOut(aviso)] if aviso else []
            aviso = VGroup(texto(f"iteración {it}", 28, BLANCO), texto("oráculo: marca", 28, ROJO)).arrange(DOWN, buff=0.15)
            aviso.move_to([5.4, -1.2, 0])
            self.play(FadeIn(aviso), *quitar, run_time=0.5)
            a[g] = -a[g]                                # el oráculo cambia el signo de la gema
            cons[1].set_value(it)
            self.play(Transform(barras[g], barra(g, a[g])), Indicate(cons[1], color=BLANCO), run_time=1.2)
            self.wait(0.6)
            mu = a.mean()
            linea = DashedLine([-6.4, base + mu * u, 0], [4.0, base + mu * u, 0], color=VERDE, stroke_width=5).set_z_index(3)
            rmu = texto("promedio", 24, VERDE).next_to(linea, UP, buff=0.06).align_to(linea, RIGHT).set_z_index(3)
            nuevo = VGroup(texto(f"iteración {it}", 28, BLANCO), texto("difusor: refleja", 28, VERDE)).arrange(DOWN, buff=0.15)
            nuevo.move_to(aviso)
            self.play(Create(linea), FadeIn(rmu), FadeOut(aviso), FadeIn(nuevo))
            aviso = nuevo
            self.wait(0.8)
            if it == 1:
                regla = MathTex(r"\text{nueva}=2\cdot\text{promedio}-\text{vieja}", font_size=36, color=VERDE).move_to([0.9, 2.45, 0])
                self.play(FadeIn(regla))
                self.wait(0.8)
            a = 2 * mu - a                              # reflexión de cada amplitud respecto al promedio
            p = a[g] ** 2 / 8 * 100
            nueva = MathTex(f"{p:.0f}" + r"\,\%" if it == 1 else f"{p:.1f}".replace(".", "{,}") + r"\,\%",
                            font_size=52, color=AMARILLO).move_to(prob)
            self.play(*[Transform(barras[i], barra(i, a[i])) for i in range(8)], run_time=1.8)
            self.play(FadeOut(prob), FadeIn(nueva), run_time=0.5)
            prob = nueva
            self.wait(1)
            self.play(FadeOut(linea), FadeOut(rmu), run_time=0.4)
        self.play(FadeOut(aviso), run_time=0.4)
        fin = VGroup(texto("se mide aquí", 28, VERDE), texto("otra iteración", 25, GRIS), texto("la bajaría al 33 %", 25, GRIS))
        fin.arrange(DOWN, buff=0.15).move_to([5.4, -1.4, 0])
        self.play(FadeIn(fin))
        self.wait(2)


VAC = "r"       # nombre del estado de las bóvedas vacías, como en el informe (el video de apoyo lo llama s')


class E12_Promedio(Scene):
    """Con 4 bóvedas: el difusor le cambia el signo a la distancia de cada amplitud al promedio."""

    def construct(self):
        self.add(titulo("El difusor con 4 bóvedas"))
        base, u, g = -0.9, 2.4, 2                    # línea de cero, alto de una amplitud 1 y bóveda de la gema
        xs = [-5.2, -3.4, -1.6, 0.2]
        a = np.full(4, 0.5)

        def barra(i, v):
            color = (ROJO if v < 0 else AMARILLO) if i == g else AZUL
            return Rectangle(width=0.8, height=max(abs(v) * u, 0.02), stroke_width=0, fill_color=color,
                             fill_opacity=0.9).move_to([xs[i], base + v * u / 2, 0])

        def panel(*m):
            grupo = VGroup(*m).arrange(DOWN, buff=0.3)
            if grupo.width > 4.7:
                grupo.scale_to_fit_width(4.7)
            return grupo.move_to([4.5, 0.9, 0])

        eje = VGroup(Line([-6.1, -2.4, 0], [-6.1, 1.9, 0], color=GRIS, stroke_width=2),
                     Line([-6.1, base, 0], [1.5, base, 0], color=GRIS, stroke_width=2))
        marcas = VGroup()
        for v, t in ((1, "1"), (0.5, r"\tfrac12"), (-0.5, r"-\tfrac12")):
            y = base + v * u
            marcas.add(Line([-6.2, y, 0], [-6.0, y, 0], color=GRIS, stroke_width=2),
                       MathTex(t, font_size=30, color=GRIS).move_to([-6.6, y, 0]))
        barras = VGroup(*[barra(i, 0.5) for i in range(4)])
        nombres = VGroup(*[MathTex(r"\mathtt{" + format(i, "02b") + "}", font_size=34, color=AMARILLO if i == g else GRIS)
                           .move_to([xs[i], -2.85, 0]) for i in range(4)])
        info = panel(texto("todas empiezan iguales", 28),
                     MathTex(r"\left(\tfrac12\right)^2=25\,\%\ \text{cada una}", font_size=40))
        self.play(Create(eje), FadeIn(marcas), FadeIn(barras), FadeIn(nombres), FadeIn(info))
        self.wait(2)

        def cambia(*m):
            nonlocal info
            nuevo = panel(*m)
            self.play(FadeOut(info), FadeIn(nuevo), run_time=0.6)
            info = nuevo

        # El oráculo marca la gema
        cambia(texto("el oráculo marca la gema", 28, ROJO), MathTex(r"\tfrac12\ \to\ -\tfrac12", font_size=44, color=ROJO))
        a[g] = -a[g]
        self.play(Transform(barras[g], barra(g, a[g])), run_time=1.2)
        self.wait(1.5)

        # El promedio
        mu = a.mean()
        ym = base + mu * u
        linea = DashedLine([-6.1, ym, 0], [1.5, ym, 0], color=VERDE, stroke_width=4).set_z_index(3)
        m14 = MathTex(r"\tfrac14", font_size=30, color=VERDE).move_to([-6.6, ym, 0])
        cambia(texto("el promedio de las cuatro", 28, VERDE),
               MathTex(r"\frac{\frac12+\frac12-\frac12+\frac12}{4}=\frac14", font_size=44, color=VERDE))
        self.play(Create(linea), FadeIn(m14))
        self.wait(2)

        # La distancia de cada amplitud al promedio
        def distancia(i, v, color, t):
            x = xs[i] + 0.58
            f = Arrow([x, ym, 0], [x, base + v * u, 0], buff=0, color=color, stroke_width=5, tip_length=0.2,
                      max_tip_length_to_length_ratio=0.5).set_z_index(4)
            return VGroup(f, MathTex(t, font_size=30, color=color).next_to(f, RIGHT, buff=0.08))

        antes = VGroup(*[distancia(i, a[i], ROJO if i == g else BLANCO, r"-\tfrac34" if i == g else r"+\tfrac14")
                         for i in range(4)])
        cambia(texto("distancia al promedio", 28),
               texto("tres están un poco por encima", 24, GRIS), texto("la gema está muy por debajo", 24, ROJO))
        self.play(LaggedStart(*[FadeIn(d) for d in antes], lag_ratio=0.2))
        self.wait(2.5)

        # El difusor le cambia el signo a cada distancia
        a = 2 * mu - a
        despues = VGroup(*[distancia(i, a[i], AMARILLO if i == g else BLANCO, r"+\tfrac34" if i == g else r"-\tfrac14")
                           for i in range(4)])
        cambia(texto("el difusor le cambia el signo", 28, VERDE), texto("a cada distancia", 28, VERDE),
               MathTex(r"\text{vac\'ias: }\tfrac14-\tfrac14=0", font_size=40),
               MathTex(r"\text{gema: }\tfrac14+\tfrac34=1", font_size=40, color=AMARILLO))
        self.play(*[Transform(barras[i], barra(i, a[i])) for i in range(4)],
                  *[Transform(antes[i], despues[i]) for i in range(4)], run_time=2.2)
        self.wait(2.5)

        # Resultado y la fórmula que falta explicar
        cambia(MathTex(r"\text{medir la gema: }1^2=100\,\%", font_size=42, color=AMARILLO),
               texto("con 4 bóvedas basta una consulta", 26))
        self.wait(1.5)
        formula = VGroup(MathTex(r"D=2|s\rangle\langle s|-I", font_size=46, color=VERDE),
                         texto("¿de dónde sale esta fórmula?", 26, GRIS)).arrange(DOWN, buff=0.2).move_to([4.5, -1.9, 0])
        self.play(FadeIn(formula, shift=UP * 0.2))
        self.wait(2.5)


class E13_Plano(Scene):
    """El estado inicial como una flecha entre el eje de la gema y el de las bóvedas vacías."""

    def construct(self):
        self.add(titulo("El estado, visto como una flecha"))
        r = VAC

        def renglon(tex, nota, y, color_nota=GRIS, tam=40):
            m = MathTex(tex, font_size=tam).move_to([-6.2, y, 0], aligned_edge=LEFT)
            n = texto(nota, 24, color_nota).move_to([6.7, y, 0], aligned_edge=RIGHT)
            return VGroup(m, n)

        r1 = renglon(r"|\phi\rangle\perp|\psi\rangle\ \Longrightarrow\ \langle\phi|\psi\rangle=0",
                     "perpendiculares: su producto da cero", 2.35)
        r2 = renglon(r"\langle j|k\rangle=\begin{cases}1&\text{si } j=k\\0&\text{si } j\neq k\end{cases}",
                     "dos bóvedas distintas son perpendiculares", 1.15)
        r3 = renglon(r"|s\rangle=\frac{1}{\sqrt N}\sum_{j=1}^{N}|j\rangle", "todas las bóvedas, parejas", -0.1, VERDE)
        r4 = renglon(r"|w\rangle\qquad |" + r + r"\rangle=\frac{1}{\sqrt{N-1}}\sum_{j\neq w}|j\rangle",
                     "la gema, y todas las vacías parejas", -1.4, AZUL)
        r5 = renglon(r"\langle w|" + r + r"\rangle=\frac{1}{\sqrt{N-1}}\sum_{j\neq w}\underbrace{\langle w|j\rangle}_{0}=0",
                     "son perpendiculares: sirven de ejes", -2.85, AMARILLO)
        for x in (r1, r2, r3, r4, r5):
            self.play(Write(x[0]), run_time=1.4)
            self.play(FadeIn(x[1]), run_time=0.5)
            self.wait(2.5)
        self.wait(1)

        # El plano de la gema y las vacías
        self.play(*[FadeOut(x) for x in (r1, r2, r3, r4, r5)])
        C, R, th = np.array([-5.6, -2.7, 0.0]), 3.7, np.arcsin(1 / np.sqrt(8))
        tip = C + R * np.array([np.cos(th), np.sin(th), 0.0])
        ejes = VGroup(Arrow(C, C + UP * (R + 0.6), buff=0, color=GRIS, stroke_width=3, tip_length=0.22),
                      Arrow(C, C + RIGHT * (R + 0.6), buff=0, color=GRIS, stroke_width=3, tip_length=0.22))
        nw = VGroup(MathTex(r"|w\rangle", font_size=40, color=AMARILLO), texto("la gema", 22, AMARILLO)).arrange(RIGHT, buff=0.15)
        nw.next_to(C + UP * (R + 0.6), RIGHT, buff=0.2).shift(DOWN * 0.2)
        nr = VGroup(MathTex(r"|" + r + r"\rangle", font_size=40, color=AZUL), texto("las vacías", 22, AZUL)).arrange(DOWN, buff=0.08)
        nr.next_to(C + RIGHT * (R + 0.6), RIGHT, buff=0.15)
        self.play(Create(ejes), FadeIn(nw), FadeIn(nr))
        suma = MathTex(r"\sum_{j}|j\rangle=|w\rangle+\sqrt{N-1}\,|" + r + r"\rangle", font_size=38, color=GRIS).move_to([3.4, 2.0, 0])
        caja = MathTex(r"|s\rangle", r"=\frac{1}{\sqrt N}", r"|w\rangle", r"+\frac{\sqrt{N-1}}{\sqrt N}", r"|" + r + r"\rangle", font_size=42)
        caja[0].set_color(VERDE), caja[2].set_color(AMARILLO), caja[4].set_color(AZUL)
        caja.move_to([3.4, 0.4, 0])
        marco = SurroundingRectangle(caja, color=BLANCO, buff=0.25, stroke_width=3)
        self.play(Write(suma))
        self.wait(1.2)
        self.play(Write(caja), Create(marco))
        self.wait(1.5)
        arco = DashedVMobject(Arc(radius=R, start_angle=0, angle=PI / 2, arc_center=C, color=GRIS, stroke_width=2), num_dashes=30)
        s = Arrow(C, tip, buff=0, color=VERDE, stroke_width=7, tip_length=0.3)
        ns = MathTex(r"|s\rangle", font_size=40, color=VERDE).move_to(tip + LEFT * 0.55 + UP * 0.4)
        self.play(GrowArrow(s), FadeIn(ns), Create(arco))
        alto = VGroup(DashedLine(tip, [C[0], tip[1], 0], color=AMARILLO, stroke_width=3),
                      MathTex(r"\tfrac{1}{\sqrt N}", font_size=32, color=AMARILLO).move_to([C[0] - 0.55, tip[1], 0]))
        ancho = VGroup(DashedLine(tip, [tip[0], C[1], 0], color=AZUL, stroke_width=3),
                       MathTex(r"\tfrac{\sqrt{N-1}}{\sqrt N}", font_size=32, color=AZUL).move_to([tip[0], C[1] - 0.5, 0]))
        self.play(Create(alto[0]), FadeIn(alto[1]), Indicate(caja[1], color=AMARILLO))
        self.play(Create(ancho[0]), FadeIn(ancho[1]), Indicate(caja[3], color=AZUL))
        lee = VGroup(texto("un poco de gema", 28, AMARILLO), texto("y mucho de bóvedas vacías", 28, AZUL)).arrange(DOWN, buff=0.15)
        lee.move_to([3.4, -1.4, 0])
        self.play(FadeIn(lee))
        self.wait(2.5)


class E14_Reflexiones(Scene):
    """El oráculo y el difusor como dos reflexiones, y de dónde sale 2|s><s| - I."""

    def construct(self):
        self.add(titulo("Dos reflexiones"))
        r = VAC
        C, R, th = np.array([-4.0, -0.55, 0.0]), 2.65, np.arcsin(1 / np.sqrt(8))
        es, en = np.array([np.cos(th), np.sin(th), 0.0]), np.array([-np.sin(th), np.cos(th), 0.0])

        def punta(a, rad=R):
            return C + rad * np.array([np.cos(a), np.sin(a), 0.0])

        def flecha(a, color):
            return Arrow(C, punta(a), buff=0, color=color, stroke_width=6, tip_length=0.25)

        def ket(t, donde, color, tam=36):
            return MathTex(r"|" + t + r"\rangle", font_size=tam, color=color).move_to(donde)

        circulo = Circle(radius=R, color=GRIS, stroke_width=2).move_to(C)
        cruz = VGroup(Line(C + LEFT * (R + 0.25), C + RIGHT * (R + 0.25), color=GRIS, stroke_width=2),
                      Line(C + DOWN * (R + 0.1), C + UP * (R + 0.1), color=GRIS, stroke_width=2))
        pw, pr = Dot(punta(PI / 2), radius=0.07, color=AMARILLO), Dot(punta(0), radius=0.07, color=AZUL)
        nw, nr = ket("w", punta(PI / 2, R + 0.3) + RIGHT * 0.45, AMARILLO), ket(r, punta(0, R + 0.5) + DOWN * 0.3, AZUL)
        s, ns = flecha(th, VERDE), ket("s", punta(th, R + 0.45), VERDE)
        self.play(Create(circulo), Create(cruz), FadeIn(pw), FadeIn(pr), FadeIn(nw), FadeIn(nr))
        self.play(GrowArrow(s), FadeIn(ns))
        self.wait(1)

        def aviso(nombre, color, *renglones):
            g = VGroup(texto(nombre, 36, color), *renglones).arrange(DOWN, buff=0.3)
            return g.move_to([3.6, 0.9, 0])

        def frase(t, k, color=BLANCO):
            return VGroup(texto(t, 26, color), MathTex(k, font_size=38, color=color)).arrange(RIGHT, buff=0.14)

        # El oráculo: de |s> a |p>
        a1 = aviso("Oráculo", ROJO, texto("le cambia el signo a la parte de la gema", 26),
                   MathTex(r"\tfrac{1}{\sqrt N}\ \longrightarrow\ -\tfrac{1}{\sqrt N}", font_size=42, color=ROJO),
                   frase("es reflejar respecto a", r"|" + r + r"\rangle", AZUL))
        guias = VGroup(DashedLine(punta(th), [C[0], punta(th)[1], 0], color=GRIS, stroke_width=2.5),
                       MathTex(r"\tfrac{1}{\sqrt N}", font_size=28).move_to([C[0] - 0.5, punta(th)[1] + 0.1, 0]),
                       DashedLine(punta(-th), [C[0], punta(-th)[1], 0], color=GRIS, stroke_width=2.5),
                       MathTex(r"-\tfrac{1}{\sqrt N}", font_size=28).move_to([C[0] - 0.6, punta(-th)[1] - 0.1, 0]))
        baja = DashedLine(punta(th), punta(-th), color=ROJO, stroke_width=3)
        p, npk = flecha(-th, ROJO), ket("p", punta(-th, R + 0.45), ROJO)
        self.play(FadeIn(a1[0]), FadeIn(a1[1]))
        self.play(Create(guias[0]), FadeIn(guias[1]))
        self.play(Create(baja), run_time=0.8)
        self.play(Create(guias[2]), FadeIn(guias[3]), FadeIn(a1[2]))
        self.play(GrowArrow(p), FadeIn(npk))
        self.play(FadeIn(a1[3]), Flash(pr, color=AZUL, flash_radius=0.3))
        self.wait(2.5)

        # El difusor: de |p> a |A>
        a2 = aviso("Difusor", VERDE, frase("refleja", r"|p\rangle"), frase("respecto a", r"|s\rangle", VERDE))
        m = C + R * np.cos(2 * th) * es
        recta = DashedLine(C - 0.5 * es, C + (R + 0.15) * es, color=VERDE, stroke_width=2.5)
        cuerda = Line(punta(-th), punta(3 * th), color=BLANCO, stroke_width=2.5)
        recto = VMobject(color=BLANCO, stroke_width=2.5).set_points_as_corners([m - 0.22 * es, m - 0.22 * es + 0.22 * en, m + 0.22 * en])
        pm_, nm = Dot(m, radius=0.07, color=BLANCO).set_z_index(5), MathTex("M", font_size=30).move_to(m + 0.32 * es + 0.3 * en)
        A, nA = flecha(3 * th, AMARILLO), ket("A", punta(3 * th, R + 0.42), AMARILLO)
        self.play(FadeOut(a1), FadeOut(guias), FadeOut(baja), FadeIn(a2))
        self.play(Create(recta))
        self.play(Create(cuerda), run_time=1.2)
        self.play(Create(recto), FadeIn(pm_), FadeIn(nm))
        self.play(GrowArrow(A), FadeIn(nA))
        cerca = texto("queda más cerca de la gema", 26, AMARILLO).next_to(a2, DOWN, buff=0.3)
        self.play(FadeIn(cerca))
        self.wait(2.5)

        # La cuenta, renglón por renglón
        self.play(FadeOut(a2), FadeOut(cerca))
        ys = [2.45, 1.75, 1.05, 0.3, -0.45, -1.15, -1.85]
        tex = [r"M=d\,|s\rangle",
               r"\overrightarrow{pM}=d\,|s\rangle-|p\rangle",
               r"\overrightarrow{pM}\perp|s\rangle",
               r"\langle s|\big(d\,|s\rangle-|p\rangle\big)=0\ \Longrightarrow\ d=\langle s|p\rangle",
               r"M=|s\rangle\langle s|p\rangle",
               r"|A\rangle=M+\overrightarrow{pM}",
               r"=2\,|s\rangle\langle s|p\rangle-|p\rangle"]
        cuenta = [MathTex(t, font_size=36).move_to([0.6, y, 0], aligned_edge=LEFT) for t, y in zip(tex, ys)]
        cuenta[6].shift(RIGHT * 0.85)
        d = Line(C, m, color=VERDE, stroke_width=8).set_z_index(3)
        nd = MathTex("d", font_size=32, color=VERDE).move_to((C + m) / 2 + 0.3 * en)
        pM = Arrow(punta(-th), m, buff=0, color=AZUL, stroke_width=6, tip_length=0.2).set_z_index(4)
        MA = Arrow(m, punta(3 * th), buff=0, color=AZUL, stroke_width=6, tip_length=0.2).set_z_index(4)

        self.play(Write(cuenta[0]), Create(d), FadeIn(nd))
        self.wait(2)
        self.play(Write(cuenta[1]), GrowArrow(pM))
        self.wait(2)
        self.play(Write(cuenta[2]), Indicate(recto, color=AMARILLO, scale_factor=1.6))
        self.wait(1.5)
        self.play(Write(cuenta[3]), run_time=2)
        self.wait(2.5)
        self.play(Write(cuenta[4]))
        self.wait(2)
        self.play(Write(cuenta[5]), TransformFromCopy(pM, MA))
        self.wait(2)
        self.play(Write(cuenta[6]))
        self.wait(2)
        final = MathTex(r"|A\rangle=\big(2\,|s\rangle\langle s|-I\big)\,|p\rangle", font_size=42, color=AMARILLO)
        final.move_to([3.6, -2.75, 0])
        marco = SurroundingRectangle(final, color=AMARILLO, buff=0.2, stroke_width=3)
        self.play(Write(final), Create(marco))
        self.wait(2.5)
        puente = VGroup(MathTex(r"M=|s\rangle\langle s|p\rangle", font_size=34, color=VERDE),
                        texto("es el promedio en cada bóveda", 24, VERDE)).arrange(RIGHT, buff=0.25)
        puente.move_to([3.5, -3.6, 0])
        self.play(FadeIn(puente), Indicate(cuenta[4], color=VERDE))
        self.wait(3)


class E15_Iteraciones(Scene):
    """Cada iteración (oráculo y difusor) gira la flecha 2 theta hacia la gema."""

    def construct(self):
        self.add(titulo("Cada iteración es un giro"))
        r = VAC
        C, R, th = np.array([-3.6, -0.8, 0.0]), 2.7, np.arcsin(1 / np.sqrt(8))
        es = np.array([np.cos(th), np.sin(th), 0.0])

        def punta(a, rad=R):
            return C + rad * np.array([np.cos(a), np.sin(a), 0.0])

        def flecha(a, color=AMARILLO, ancho=7):
            return Arrow(C, punta(a), buff=0, color=color, stroke_width=ancho, tip_length=0.26).set_z_index(3)

        def ket(t, donde, color, tam=36):
            return MathTex(r"|" + t + r"\rangle", font_size=tam, color=color).move_to(donde)

        def fila(nombre, angulo, prob, y, color=BLANCO):
            return VGroup(texto(nombre, 26, color).move_to([0.9, y, 0], aligned_edge=LEFT),
                          MathTex(angulo, font_size=38, color=color).move_to([4.35, y, 0]),
                          texto(prob, 28, color).move_to([6.0, y, 0]))

        circulo = Circle(radius=R, color=GRIS, stroke_width=2).move_to(C)
        cruz = VGroup(Line(C + LEFT * (R + 0.25), C + RIGHT * (R + 0.25), color=GRIS, stroke_width=2),
                      Line(C + DOWN * (R + 0.1), C + UP * (R + 0.1), color=GRIS, stroke_width=2))
        pw, pr = Dot(punta(PI / 2), radius=0.08, color=AMARILLO), Dot(punta(0), radius=0.07, color=AZUL)
        nw = VGroup(ket("w", ORIGIN, AMARILLO), texto("la gema", 22, AMARILLO)).arrange(RIGHT, buff=0.12)
        nw.move_to(punta(PI / 2, R + 0.32) + RIGHT * 0.3, aligned_edge=LEFT)
        nr = ket(r, punta(0, R + 0.5) + DOWN * 0.3, AZUL)
        recta = DashedLine(C - 0.5 * es, C + (R + 0.15) * es, color=VERDE, stroke_width=2.5)
        s0 = Arrow(C, punta(th), buff=0, color=VERDE, stroke_width=4, tip_length=0.2)
        ns = ket("s", punta(th, R + 0.45), VERDE)
        estado = flecha(th)

        rad = 1.35
        arco0 = Arc(radius=rad, start_angle=0, angle=th, arc_center=C, color=VERDE, stroke_width=4)
        nth = MathTex(r"\theta", font_size=30, color=VERDE).move_to(punta(th / 2, rad + 0.3))
        arco1 = Arc(radius=rad, start_angle=th, angle=2 * th, arc_center=C, color=AMARILLO, stroke_width=4)
        n2a = MathTex(r"2\theta", font_size=30, color=AMARILLO).move_to(punta(2 * th, rad + 0.36))
        n2a.add_background_rectangle(color=FONDO, opacity=1, buff=0.05).set_z_index(4)
        arco2 = Arc(radius=rad, start_angle=3 * th, angle=2 * th, arc_center=C, color=AMARILLO, stroke_width=4)
        n2b = MathTex(r"2\theta", font_size=30, color=AMARILLO).move_to(punta(4 * th, rad + 0.36))
        n2b.add_background_rectangle(color=FONDO, opacity=1, buff=0.05).set_z_index(4)

        pasos = VGroup(
            VGroup(texto("Oráculo: refleja respecto a", 26, ROJO),
                   MathTex(r"|" + r + r"\rangle", font_size=36, color=ROJO)).arrange(RIGHT, buff=0.14),
            VGroup(texto("Difusor: refleja respecto a", 26, VERDE),
                   MathTex(r"|s\rangle", font_size=36, color=VERDE)).arrange(RIGHT, buff=0.14),
        ).arrange(DOWN, buff=0.28, aligned_edge=LEFT).move_to([3.9, 2.15, 0])
        cab = VGroup(texto("ángulo", 22, GRIS).move_to([4.35, 0.95, 0]),
                     texto("probabilidad", 22, GRIS).move_to([6.0, 0.95, 0]))
        f0 = fila("al inicio", r"\theta", "12,5 %", 0.4, VERDE)
        f1 = fila("1 iteración", r"3\theta", "78,1 %", -0.2)
        f2 = fila("2 iteraciones", r"5\theta", "94,5 %", -0.8, AMARILLO)
        cierre = VGroup(texto("cada iteración gira la flecha", 28, AMARILLO),
                        VGroup(MathTex(r"2\theta", font_size=42, color=AMARILLO),
                               texto("hacia la gema", 28, AMARILLO)).arrange(RIGHT, buff=0.18)
                        ).arrange(DOWN, buff=0.2).move_to([3.9, -2.3, 0])

        def refleja(a, b, color, cual):
            cuerda = DashedLine(punta(a), punta(b), color=color, stroke_width=3)
            self.play(Indicate(pasos[cual], color=color, scale_factor=1.08), Create(cuerda), run_time=0.8)
            self.play(Transform(estado, flecha(b)), run_time=1.0)
            self.play(FadeOut(cuerda), run_time=0.3)

        self.play(Create(circulo), Create(cruz), FadeIn(pw), FadeIn(pr), FadeIn(nw), FadeIn(nr))
        self.play(Create(recta), GrowArrow(s0), FadeIn(ns))
        self.play(Create(arco0), FadeIn(nth), FadeIn(cab), FadeIn(f0))
        self.add(estado)
        self.wait(1.5)

        # Primera iteración: de theta a 3 theta
        self.play(FadeIn(pasos))
        refleja(th, -th, ROJO, 0)
        refleja(-th, 3 * th, VERDE, 1)
        self.play(Create(arco1), FadeIn(n2a), FadeIn(f1))
        self.wait(2)

        # Segunda iteración: de 3 theta a 5 theta
        self.add(flecha(3 * th, ancho=4).set_opacity(0.3).set_z_index(1))
        refleja(3 * th, -3 * th, ROJO, 0)
        refleja(-3 * th, 5 * th, VERDE, 1)
        self.play(Create(arco2), FadeIn(n2b), FadeIn(f2))
        self.play(Flash(pw, color=AMARILLO, flash_radius=0.45), FadeIn(cierre))
        self.wait(3)


class E16_CuandoParar(Scene):
    """Con una iteración de más la flecha se pasa de la gema: de ahí sale cuántas iteraciones hacer."""

    def construct(self):
        self.add(titulo("¿Cuándo parar?"))
        r = VAC
        C, R, th = np.array([-3.6, -0.8, 0.0]), 2.7, np.arcsin(1 / np.sqrt(8))

        def punta(a, rad=R):
            return C + rad * np.array([np.cos(a), np.sin(a), 0.0])

        def flecha(a, color=AMARILLO, ancho=7):
            return Arrow(C, punta(a), buff=0, color=color, stroke_width=ancho, tip_length=0.26).set_z_index(3)

        def ket(t, donde, color, tam=36):
            return MathTex(r"|" + t + r"\rangle", font_size=tam, color=color).move_to(donde)

        def fila(nombre, angulo, prob, y, color=BLANCO):
            return VGroup(texto(nombre, 26, color).move_to([0.9, y, 0], aligned_edge=LEFT),
                          MathTex(angulo, font_size=38, color=color).move_to([4.35, y, 0]),
                          texto(prob, 28, color).move_to([6.0, y, 0]))

        def altura(a, color=AMARILLO):
            pie = np.array([C[0], punta(a)[1], 0.0])
            return VGroup(Line(punta(a), pie, color=color, stroke_width=2.5),
                          Line(C, pie, color=color, stroke_width=10)).set_z_index(2)

        def renglon(t, tex, y, color=BLANCO, tam=44):
            return VGroup(texto(t, 26, GRIS).move_to([3.9, y, 0]),
                          MathTex(tex, font_size=tam, color=color).move_to([3.9, y - 0.65, 0]))

        circulo = Circle(radius=R, color=GRIS, stroke_width=2).move_to(C)
        cruz = VGroup(Line(C + LEFT * (R + 0.25), C + RIGHT * (R + 0.25), color=GRIS, stroke_width=2),
                      Line(C + DOWN * (R + 0.1), C + UP * (R + 0.1), color=GRIS, stroke_width=2))
        pw, pr = Dot(punta(PI / 2), radius=0.08, color=AMARILLO), Dot(punta(0), radius=0.07, color=AZUL)
        nw = VGroup(ket("w", ORIGIN, AMARILLO), texto("la gema", 22, AMARILLO)).arrange(RIGHT, buff=0.12)
        nw.move_to(punta(PI / 2, R + 0.32) + RIGHT * 0.3, aligned_edge=LEFT)
        nr = ket(r, punta(0, R + 0.5) + DOWN * 0.3, AZUL)

        lema = texto("probabilidad = altura al cuadrado", 26, AMARILLO).move_to([3.9, 2.45, 0])
        cab = VGroup(texto("ángulo", 22, GRIS).move_to([4.35, 1.75, 0]),
                     texto("probabilidad", 22, GRIS).move_to([6.0, 1.75, 0]))
        filas = [fila("al inicio", r"\theta", "12,5 %", 1.2),
                 fila("1 iteración", r"3\theta", "78,1 %", 0.6),
                 fila("2 iteraciones", r"5\theta", "94,5 %", 0.0, AMARILLO),
                 fila("3 iteraciones", r"7\theta", "33,0 %", -0.6, ROJO)]
        aviso = texto("una de más: la flecha se pasa de la gema", 24, ROJO).move_to([3.9, -1.4, 0])
        estado, alt = flecha(th), altura(th)

        self.play(Create(circulo), Create(cruz), FadeIn(pw), FadeIn(pr), FadeIn(nw), FadeIn(nr))
        self.play(GrowArrow(estado), FadeIn(lema))
        self.play(Create(alt), FadeIn(cab), FadeIn(filas[0]))
        self.wait(1.5)

        # Dos iteraciones: la flecha sube hasta quedar casi sobre la gema
        for i in (1, 2):
            self.add(flecha((2 * i - 1) * th, ancho=4).set_opacity(0.3).set_z_index(1))
            self.play(Rotate(estado, 2 * th, about_point=C), Transform(alt, altura((2 * i + 1) * th)), run_time=1.5)
            self.play(FadeIn(filas[i]))
            self.wait(1.3)
        self.play(Flash(pw, color=AMARILLO, flash_radius=0.45))
        self.wait(0.8)

        # Una iteración de más: se pasa de la vertical y la altura baja
        self.add(flecha(5 * th, ancho=4).set_opacity(0.3).set_z_index(1))
        self.play(Rotate(estado, 2 * th, about_point=C), Transform(alt, altura(7 * th, ROJO)), run_time=1.6)
        self.play(estado.animate.set_color(ROJO), FadeIn(filas[3]), FadeIn(aviso))
        self.wait(3)

        # La regla: (2k + 1) theta lo más cerca posible de 90 grados
        self.play(FadeOut(lema), FadeOut(cab), FadeOut(aviso), *[FadeOut(f) for f in filas])
        g1 = renglon("ángulo después de k iteraciones", r"(2k+1)\,\theta", 2.45)
        g2 = renglon("probabilidad de encontrar la gema", r"P_k=\sin^2\!\big((2k+1)\,\theta\big)", 1.0)
        g3 = renglon("se para lo más cerca de 90°", r"k=\left\lfloor\tfrac{\pi}{4}\sqrt{N}\,\right\rfloor", -0.4, AMARILLO, 52)
        g3[1].move_to([3.9, -1.5, 0])
        marco = SurroundingRectangle(g3[1], color=AMARILLO, buff=0.2, stroke_width=3)
        for g in (g1, g2):
            self.play(FadeIn(g[0]), Write(g[1]))
            self.wait(2)
        self.play(FadeIn(g3[0]), Write(g3[1]))
        self.play(Create(marco))
        self.wait(1.5)
        fin = texto("con 8 bóvedas: 2 iteraciones", 28, AMARILLO).move_to([3.9, -2.85, 0])
        self.add(estado.copy().set_opacity(0.3).set_z_index(1))
        self.play(Transform(estado, flecha(5 * th)), Transform(alt, altura(5 * th)), FadeIn(fin))
        self.play(Flash(pw, color=AMARILLO, flash_radius=0.45))
        self.wait(3)
