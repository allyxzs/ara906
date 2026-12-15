#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460) — bancada do ARA 906."""
import math
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
F = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
FM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
GRADE = ["S.......", ".####.#.", "....#.#.", ".##.#...", ".#...##.", ".#.###..", "...#...G"]
CAMINHO = [(0, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (0, 7),
           (1, 7), (2, 7), (3, 7), (4, 7), (5, 7), (6, 7)]


def fonte(tam, mono=False):
    return ImageFont.truetype(FM if mono else F, tam)


def quadro(fase):
    img = Image.new("RGB", (820, 460), (43, 33, 24))
    d = ImageDraw.Draw(img)
    for x in range(0, 820, 118):  # tábuas da bancada
        d.rectangle([x, 0, x + 116, 460], fill=(74, 52, 33))
    d.rectangle([40, 26, 780, 84], fill=(29, 23, 16), outline=(201, 151, 63), width=3)
    d.text((410, 55), "ARA 906 · ROBÓTICA", font=fonte(30), fill=(240, 197, 105), anchor="mm")
    d.rectangle([150, 96, 670, 128], fill=(247, 232, 176), outline=(184, 134, 11), width=2)
    d.text((410, 112), "ROBÔ SIMULADO (brinquedo) — sem hardware", font=fonte(15, True),
           fill=(90, 67, 0), anchor="mm")
    # pegboard esquerdo + braço animado
    d.rectangle([50, 145, 400, 425], fill=(107, 74, 42), outline=(51, 36, 22), width=6)
    for x in range(72, 395, 26):
        for y in range(165, 420, 26):
            d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(61, 42, 22))
    d.rectangle([70, 160, 380, 410], fill=(253, 246, 224))
    t1 = math.radians(35 + 28 * math.sin(fase * math.pi))
    t2 = math.radians(-55 + 40 * math.sin(fase * math.pi + 0.6))
    bx, by, esc = 150, 350, 42
    cx, cy = bx + 3 * esc * math.cos(t1), by - 3 * esc * math.sin(t1)
    px, py = cx + 2 * esc * math.cos(t1 + t2), cy - 2 * esc * math.sin(t1 + t2)
    d.ellipse([bx - 150, by - 150, bx + 150, by + 60], outline=(201, 176, 120), width=2)
    d.line([70, 385, 380, 385], fill=(138, 109, 59), width=4)
    d.line([bx, by, cx, cy], fill=(179, 84, 30), width=16)
    d.line([cx, cy, px, py], fill=(46, 111, 106), width=13)
    for (x, y, r) in [(bx, by, 15), (cx, cy, 12), (px, py, 9)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(51, 48, 42))
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(240, 197, 105))
    d.text((225, 178), "braço de 2 elos", font=fonte(18), fill=(51, 48, 42), anchor="mm")
    # grade A* direita, robô andando
    d.rectangle([425, 145, 775, 425], fill=(253, 246, 224), outline=(51, 36, 22), width=6)
    d.text((600, 168), "rota A* · custo 13", font=fonte(18), fill=(51, 48, 42), anchor="mm")
    cel, gx, gy = 38, 455, 190
    for r, linha in enumerate(GRADE):
        for c, ch in enumerate(linha):
            cor = {"#": (90, 70, 50), "S": (46, 111, 106), "G": (179, 84, 30)}.get(ch, (239, 227, 194))
            d.rounded_rectangle([gx + c * cel, gy + r * cel, gx + c * cel + cel - 3,
                                 gy + r * cel + cel - 3], 5, fill=cor)
    passos = 1 + int(fase * (len(CAMINHO) - 1))
    pts = [(gx + c * cel + 17, gy + r * cel + 17) for r, c in CAMINHO[:passos]]
    if len(pts) > 1:
        d.line(pts, fill=(201, 151, 63), width=6, joint="curve")
    rx, ry = pts[-1]
    d.ellipse([rx - 12, ry - 12, rx + 12, ry + 12], fill=(51, 48, 42))
    d.ellipse([rx - 6, ry - 4, rx - 1, ry + 1], fill=(240, 197, 105))
    d.ellipse([rx + 2, ry - 4, rx + 7, ry + 1], fill=(240, 197, 105))
    return img


def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    quadro(0.5).save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [quadro(i / 11) for i in range(12)]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=180, loop=0)
    print("assets/print.png e assets/demo.gif gerados (820x460, 12 quadros)")


if __name__ == "__main__":
    main()
