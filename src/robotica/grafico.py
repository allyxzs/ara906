"""grafico.svg do ARA 906, gerado pelo próprio código (determinístico)."""
from __future__ import annotations

from .core import demo


def grafico_svg() -> str:
    d = demo()
    serie = d["pid_serie"]
    alvo = d["pid"]["alvo"]
    W, H = 820, 460
    # painel esquerdo: resposta do PID; direito: grade + rota A*
    x0, y0, pw, ph = 60, 70, 430, 320
    vmax = 13.0
    def px(i): return x0 + i / (len(serie) - 1) * pw
    def py(v): return y0 + ph - (v / vmax) * ph
    pontos = " ".join(f"{px(i):.1f},{py(v):.1f}" for i, v in enumerate(serie))
    grade, caminho = d["grade"], set(map(tuple, d["rota"]["caminho"]))
    cel, gx, gy = 36, 540, 80
    celulas = []
    for r, linha in enumerate(grade):
        for c, ch in enumerate(linha):
            if ch == "#":
                cor = "#5a4632"
            elif ch == "S":
                cor = "#2e6f6a"
            elif ch == "G":
                cor = "#b3541e"
            elif (r, c) in caminho:
                cor = "#f0c569"
            else:
                cor = "#efe3c2"
            celulas.append(f'<rect x="{gx + c * cel}" y="{gy + r * cel}" '
                           f'width="{cel - 3}" height="{cel - 3}" rx="5" fill="{cor}"/>')
    rota_pts = " ".join(f"{gx + c * cel + 16},{gy + r * cel + 16}"
                        for r, c in d["rota"]["caminho"])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" fill="#fdf6e0"/>
<text x="40" y="42" font-family="Georgia,serif" font-size="24" fill="#33302a">ARA 906 · Robótica simulada</text>
<text x="{x0}" y="{y0 - 12}" font-family="monospace" font-size="14" fill="#33302a">PID: resposta ao alvo {alvo:.0f} (Kp=3 Ki=1.5 Kd=0.2)</text>
<line x1="{x0}" y1="{py(alvo):.1f}" x2="{x0 + pw}" y2="{py(alvo):.1f}" stroke="#b3541e" stroke-dasharray="6 4"/>
<polyline points="{pontos}" fill="none" stroke="#2e6f6a" stroke-width="3"/>
<rect x="{x0}" y="{y0}" width="{pw}" height="{ph}" fill="none" stroke="#c9b078"/>
<text x="{x0}" y="{y0 + ph + 24}" font-family="monospace" font-size="13" fill="#33302a">final {d['pid']['final']:.3f} · pico {d['pid']['pico']:.3f} · sobressinal {d['pid']['sobressinal_pct']:.1f}%</text>
<text x="{gx}" y="{gy - 14}" font-family="monospace" font-size="14" fill="#33302a">A*: custo {d['rota']['custo']}</text>
{chr(10).join(celulas)}
<polyline points="{rota_pts}" fill="none" stroke="#b3541e" stroke-width="4" stroke-linejoin="round"/>
<text x="40" y="{H - 18}" font-family="monospace" font-size="12" fill="#8a6d3b">modelo de brinquedo, sem hardware · gerado por ./bin/ara906 grafico</text>
</svg>
"""
