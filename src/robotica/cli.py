"""CLI do ARA 906 — Robótica (simulada, local, só stdlib)."""
from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import (astar, cinematica_direta, cinematica_inversa, demo,
                   desenhar_rota, simular_pid)
from .grafico import grafico_svg
from .server import PORTA, servir


def _cmd_demo(_args) -> int:
    d = demo()
    b, inv, rota, pid = d["braco"], d["inversa"], d["rota"], d["pid"]
    print("ARA 906 — Robótica (percepção, planejamento e controle)")
    print(f"[{d['rotulo']}]")
    print(f"Braço 2 elos (L1={b['l1']:.0f}, L2={b['l2']:.0f}), θ1={b['t1']:.0f}° θ2={b['t2']:.0f}°:")
    print(f"  cotovelo ({b['cotovelo'][0]:.3f}, {b['cotovelo'][1]:.3f})")
    print(f"  ponta    ({b['ponta'][0]:.3f}, {b['ponta'][1]:.3f})  alcance {b['alcance'][0]:.0f}..{b['alcance'][1]:.0f}")
    print(f"Cinemática inversa p/ alvo ({inv['alvo'][0]:.0f}, {inv['alvo'][1]:.0f}): "
          f"θ1={inv['angulos'][0]:.2f}° θ2={inv['angulos'][1]:.2f}°")
    print(f"A* na grade {len(d['grade'])}x{len(d['grade'][0])}: custo ótimo {rota['custo']} "
          f"({rota['passos']} células, {rota['expandidos']} nós expandidos)")
    for linha in rota["desenho"]:
        print(f"  {linha}")
    print(f"PID (alvo {pid['alvo']:.0f}, Kp={pid['kp']} Ki={pid['ki']} Kd={pid['kd']}): "
          f"final {pid['final']:.3f}, pico {pid['pico']:.3f}, "
          f"sobressinal {pid['sobressinal_pct']:.1f}%, acomoda em {pid['acomodacao_s']:.1f}s")
    return 0


def _cmd_braco(args) -> int:
    if args.alvo:
        x, y = args.alvo
        ang = cinematica_inversa(args.l1, args.l2, x, y, not args.cotovelo_baixo)
        if ang is None:
            print(f"alvo ({x}, {y}) inalcançável: alcance "
                  f"{abs(args.l1 - args.l2):.2f}..{args.l1 + args.l2:.2f}")
            return 1
        print(f"θ1={ang[0]:.3f}° θ2={ang[1]:.3f}° "
              f"({'cotovelo para baixo' if args.cotovelo_baixo else 'cotovelo para cima'})")
        return 0
    pose = cinematica_direta(args.l1, args.l2, args.t1, args.t2)
    print(f"cotovelo ({pose.cotovelo[0]:.3f}, {pose.cotovelo[1]:.3f})")
    print(f"ponta    ({pose.ponta[0]:.3f}, {pose.ponta[1]:.3f})")
    return 0


def _cmd_rota(args) -> int:
    with open(args.arquivo, encoding="utf-8") as f:
        grade = f.read().splitlines()
    rota = astar(grade)
    if not rota["encontrado"]:
        print(f"sem rota de S até G ({rota['expandidos']} nós expandidos)")
        return 1
    from .core import analisar_grade
    grade_limpa, _, _ = analisar_grade(grade)
    for linha in desenhar_rota(grade_limpa, rota["caminho"]):
        print(linha)
    print(f"custo ótimo {rota['custo']} · {len(rota['caminho'])} células · "
          f"{rota['expandidos']} nós expandidos")
    return 0


def _cmd_pid(args) -> int:
    r = simular_pid(alvo=args.alvo, kp=args.kp, ki=args.ki, kd=args.kd,
                    dt=args.dt, passos=args.passos)
    if args.json:
        print(json.dumps({k: r[k] for k in ("alvo", "kp", "ki", "kd", "final",
                                            "pico", "sobressinal_pct",
                                            "erro_final", "acomodacao_s")},
                         ensure_ascii=False))
    else:
        print(f"PID simulado: alvo {r['alvo']} Kp={r['kp']} Ki={r['ki']} Kd={r['kd']}")
        print(f"final {r['final']:.3f} · pico {r['pico']:.3f} · "
              f"sobressinal {r['sobressinal_pct']:.1f}% · "
              f"erro final {r['erro_final']:.3f} · acomoda em {r['acomodacao_s']:.1f}s")
    return 0


def _cmd_grafico(args) -> int:
    destino = args.arquivo or "assets/grafico.svg"
    with open(destino, "w", encoding="utf-8", newline="\n") as f:
        f.write(grafico_svg())
    print(f"gráfico escrito em {destino}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="ara906",
        description="ARA 906 — Robótica simulada: braço de 2 elos, A* e PID "
                    "(modelo de brinquedo, sem hardware, 100% local).")
    p.add_argument("--version", action="version", version=f"ara906 {__version__}")
    sub = p.add_subparsers(dest="comando")
    sub.add_parser("demo", help="demonstração determinística offline")
    b = sub.add_parser("braco", help="cinemática direta (--t1/--t2) ou inversa (--alvo X Y)")
    b.add_argument("--l1", type=float, default=3.0)
    b.add_argument("--l2", type=float, default=2.0)
    b.add_argument("--t1", type=float, default=35.0)
    b.add_argument("--t2", type=float, default=-55.0)
    b.add_argument("--alvo", type=float, nargs=2, metavar=("X", "Y"))
    b.add_argument("--cotovelo-baixo", action="store_true")
    r = sub.add_parser("rota", help="A* numa grade de arquivo (# . S G)")
    r.add_argument("arquivo")
    c = sub.add_parser("pid", help="simula o controlador PID (planta de brinquedo)")
    c.add_argument("--alvo", type=float, default=10.0)
    c.add_argument("--kp", type=float, default=3.0)
    c.add_argument("--ki", type=float, default=1.5)
    c.add_argument("--kd", type=float, default=0.2)
    c.add_argument("--dt", type=float, default=0.1)
    c.add_argument("--passos", type=int, default=100)
    c.add_argument("--json", action="store_true")
    g = sub.add_parser("grafico", help="gera o grafico.svg (PID + rota A*)")
    g.add_argument("arquivo", nargs="?")
    s = sub.add_parser("serve", help=f"bancada web em http://127.0.0.1:{PORTA}")
    s.add_argument("--porta", type=int, default=PORTA)
    args = p.parse_args(argv)
    try:
        if args.comando == "demo":
            return _cmd_demo(args)
        if args.comando == "braco":
            return _cmd_braco(args)
        if args.comando == "rota":
            return _cmd_rota(args)
        if args.comando == "pid":
            return _cmd_pid(args)
        if args.comando == "grafico":
            return _cmd_grafico(args)
        if args.comando == "serve":
            servir(args.porta)
            return 0
    except (ValueError, OSError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 2
    p.print_help()
    return 0
