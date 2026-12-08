"""Genera el «mapa de recorrido» del ejercicio: una imagen general y una por capítulo con la etapa actual destacada.

Estilo derivado de Priorizacion_espacial_flujograma_unico.drawio (paleta y niveles). Salida en assets/recorrido/:
SVG (fuente editable) y PNG (para los notebooks; requiere Google Chrome o Chromium en modo headless).

Uso:  python scripts/generar_recorrido.py [--solo-svg]
"""
from __future__ import annotations

import argparse
import html
import shutil
import subprocess
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "assets" / "recorrido"
ANCHO, ALTO = 1600, 430
FUENTE = "Helvetica, Arial, 'Liberation Sans', sans-serif"

# Paleta del diagrama drawio
TEXTO = "#243b35"
FLECHA = "#788b82"
NIVELES = {
    "inicio": dict(fondo="#f0f3f1", borde="#c6d0ca", acento="#4f6b5f"),
    "01": dict(fondo="#edf3f7", borde="#bacbd7", acento="#365d76", titulo="NIVEL 01 · Conocer"),
    "02": dict(fondo="#edf3e9", borde="#bfceb7", acento="#436747", titulo="NIVEL 02 · Diagnosticar"),
    "03": dict(fondo="#f7f1e5", borde="#d9c9a7", acento="#795a2e", titulo="NIVEL 03 · Decidir"),
    "mesa": dict(fondo="#e0ebe3", borde="#a8bdad", acento="#436747"),
}

# Capítulos en orden narrativo: id, nivel, x, y, ancho, alto, código, título (líneas), subtítulo, opcional
CAPITULOS = [
    ("inicio", "inicio", 20, 140, 172, 150, "Punto de partida", ["¿Dónde", "conviene empezar", "a restaurar?"], "", False),
    ("01", "01", 232, 145, 171, 140, "01", ["Conocer", "el territorio"], "Área de estudio · 30 m", False),
    ("02A", "02", 465, 82, 210, 140, "02A", ["La historia", "del bosque"], "Pérdidas y usos", False),
    ("02B", "02", 685, 82, 210, 140, "02B", ["Relieve", "y vegetación"], "Pendiente · NDVI", False),
    ("02C", "02", 465, 238, 210, 140, "02C", ["El agua", "y sus orillas"], "Cauces y franjas", False),
    ("02D", "02", 685, 238, 210, 140, "02D", ["Los fragmentos", "del bosque"], "Parches y conexiones", False),
    ("03A", "03", 950, 82, 210, 140, "03A", ["Decidir", "con criterios"], "Modelos A y B", False),
    ("03B", "03", 1170, 82, 210, 140, "03B", ["Leer y explicar", "el mapa"], "Sitios y fichas", False),
    ("03C", "03", 950, 238, 210, 140, "03C · opcional", ["¿Y si decidimos", "distinto?"], "Sensibilidad", True),
    ("mesa", "mesa", 1415, 140, 165, 150, "Mesa territorial", ["Del mapa", "a la decisión"], "ROAM · Modelo C", False),
]
PANELES = [("01", 215, 40, 205, 360), ("02", 448, 40, 465, 360), ("03", 933, 40, 465, 360)]
ORDEN = [c[0] for c in CAPITULOS]


def t(x, y, s, tam=16, peso="normal", color=TEXTO, ancla="middle", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{FUENTE}" font-size="{tam}" font-weight="{peso}" '
            f'fill="{color}" text-anchor="{ancla}" {extra}>{html.escape(s)}</text>')


def flecha(d, punteada=False, opacidad=1.0):
    guion = ' stroke-dasharray="6 5"' if punteada else ""
    return (f'<path d="{d}" stroke="{FLECHA}" stroke-width="2.2" fill="none"'
            f'{guion} marker-end="url(#punta)" opacity="{opacidad}"/>')


def svg(actual: str | None) -> str:
    """Construye el SVG; actual=None produce la vista general sin destacar."""
    pos = ORDEN.index(actual) if actual else None
    partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{ANCHO}" height="{ALTO}" '
              f'viewBox="0 0 {ANCHO} {ALTO}">',
              '<defs><marker id="punta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
              f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{FLECHA}"/></marker>'
              '<filter id="sombra" x="-10%" y="-10%" width="120%" height="130%">'
              '<feDropShadow dx="0" dy="3" stdDeviation="4" flood-opacity="0.25"/></filter></defs>',
              f'<rect width="{ANCHO}" height="{ALTO}" fill="#ffffff"/>']

    for nivel, x, y, w, h in PANELES:
        c = NIVELES[nivel]
        partes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="{c["fondo"]}" '
                      f'stroke="{c["borde"]}" stroke-width="2"/>')
        partes.append(t(x + 18, y + 30, c["titulo"], 18, "bold", c["acento"], "start"))

    def estado(cid, opcional):
        if pos is None:
            return "normal"
        i = ORDEN.index(cid)
        if i == pos:
            return "actual"
        if i < pos and not opcional:
            return "hecho"
        return "pendiente" if i > pos else "normal"

    # Flechas (antes de las tarjetas para quedar debajo)
    op = lambda cid: 0.35 if estado(cid, cid == "03C") == "pendiente" else 1.0  # noqa: E731
    partes += [
        flecha("M192,215 H228", opacidad=op("01")),
        flecha("M403,215 H444", opacidad=op("02A")),
        flecha("M913,215 H923 V152 H946", opacidad=op("03A")),
        flecha("M1160,152 H1166", opacidad=op("03B")),
        flecha("M1055,222 V234", punteada=True, opacidad=op("03C")),
        flecha("M1380,152 H1405 V215 H1411", opacidad=op("mesa")),
    ]

    for cid, nivel, x, y, w, h, codigo, titulo, sub, opcional in CAPITULOS:
        c = NIVELES[nivel]
        e = estado(cid, opcional)
        cx = x + w / 2
        fondo, color, color_sub, filtro, grosor = "#ffffff", TEXTO, "#5b6f66", "", 1.6
        if cid in ("inicio", "mesa"):
            fondo = c["fondo"]
        if e == "actual":
            fondo, color, color_sub, filtro, grosor = c["acento"], "#ffffff", "#e8efe9", ' filter="url(#sombra)"', 0
        opac = 0.45 if e == "pendiente" else 1.0
        guion = ' stroke-dasharray="7 5"' if opcional and e != "actual" else ""
        partes.append(f'<g opacity="{opac}">')
        partes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="{fondo}" '
                      f'stroke="{c["borde"] if e != "actual" else c["acento"]}" stroke-width="{grosor}"{guion}{filtro}/>')
        y0 = y + 26
        if e == "actual":
            partes.append(t(cx, y0 - 2, "▼ USTED ESTÁ AQUÍ", 12, "bold", "#ffffff", extra='letter-spacing="1.2"'))
        etiqueta = codigo + ("  ✓" if e == "hecho" else "")
        partes.append(t(cx, y0 + 24, etiqueta, 17 if len(codigo) < 6 else 15, "bold",
                        color if e == "actual" else c["acento"]))
        for k, linea in enumerate(titulo):
            partes.append(t(cx, y0 + 50 + 22 * k, linea, 18, "bold", color))
        if sub:
            partes.append(t(cx, y0 + 50 + 22 * len(titulo) + 10, sub, 14, "normal", color_sub))
        partes.append("</g>")
    partes.append("</svg>")
    return "\n".join(partes)


def a_png(svg_path: Path, png_path: Path) -> bool:
    chrome = next((shutil.which(n) for n in ("google-chrome", "chromium", "chromium-browser") if shutil.which(n)),
                  None)
    if not chrome:
        return False
    with tempfile.TemporaryDirectory() as tmp:
        pagina = Path(tmp) / "p.html"
        pagina.write_text(f'<html><body style="margin:0">{svg_path.read_text(encoding="utf-8")}</body></html>',
                          encoding="utf-8")
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
                        f"--user-data-dir={tmp}/perfil",
                        f"--window-size={ANCHO},{ALTO}", "--force-device-scale-factor=1.5",
                        f"--screenshot={png_path}", pagina.as_uri()],
                       check=True, capture_output=True, timeout=120)
    return png_path.is_file()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--solo-svg", action="store_true")
    args = ap.parse_args()
    SALIDA.mkdir(parents=True, exist_ok=True)
    for actual in [None, *ORDEN]:
        nombre = f"recorrido_{actual or 'general'}"
        s = SALIDA / f"{nombre}.svg"
        s.write_text(svg(actual), encoding="utf-8")
        ok = False if args.solo_svg else a_png(s, SALIDA / f"{nombre}.png")
        print(f"{nombre}: svg{' + png' if ok else ''}")


if __name__ == "__main__":
    main()
