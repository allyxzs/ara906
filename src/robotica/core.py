"""Núcleo do ARA 906 — Robótica (simulada, sem hardware).

Cinemática de braço planar de 2 elos, planejamento A* em grade e
controlador PID sobre uma planta simulada de primeira ordem.
Tudo é modelo de brinquedo, rotulado como tal: nenhum robô real,
nenhum sensor, nenhuma rede.
"""
from __future__ import annotations

import heapq
import math
from dataclasses import dataclass

# ---------------------------------------------------------------- braço 2 elos

@dataclass(frozen=True)
class Pose:
    cotovelo: tuple[float, float]
    ponta: tuple[float, float]


def cinematica_direta(l1: float, l2: float, t1_graus: float, t2_graus: float) -> Pose:
    """Posição do cotovelo e da ponta dados os ângulos das juntas (graus)."""
    if l1 <= 0 or l2 <= 0:
        raise ValueError("comprimentos dos elos devem ser positivos")
    t1 = math.radians(t1_graus)
    t12 = t1 + math.radians(t2_graus)
    cotovelo = (l1 * math.cos(t1), l1 * math.sin(t1))
    ponta = (cotovelo[0] + l2 * math.cos(t12), cotovelo[1] + l2 * math.sin(t12))
    return Pose(cotovelo, ponta)


def cinematica_inversa(l1: float, l2: float, x: float, y: float,
                       cotovelo_para_cima: bool = True) -> tuple[float, float] | None:
    """Ângulos (t1, t2) em graus para a ponta alcançar (x, y); None se inalcançável."""
    if l1 <= 0 or l2 <= 0:
        raise ValueError("comprimentos dos elos devem ser positivos")
    d2 = x * x + y * y
    d = math.sqrt(d2)
    if d > l1 + l2 + 1e-12 or d < abs(l1 - l2) - 1e-12:
        return None
    cos_t2 = max(-1.0, min(1.0, (d2 - l1 * l1 - l2 * l2) / (2 * l1 * l2)))
    t2 = math.acos(cos_t2)
    if not cotovelo_para_cima:
        t2 = -t2
    t1 = math.atan2(y, x) - math.atan2(l2 * math.sin(t2), l1 + l2 * math.cos(t2))
    return (math.degrees(t1), math.degrees(t2))


def alcance(l1: float, l2: float) -> tuple[float, float]:
    """(raio mínimo, raio máximo) alcançável pela ponta."""
    return (abs(l1 - l2), l1 + l2)

# ---------------------------------------------------------------- A* em grade

def analisar_grade(linhas: list[str]) -> tuple[list[str], tuple[int, int], tuple[int, int]]:
    """Valida a grade ('#' parede, '.' livre, 'S' início, 'G' objetivo)."""
    grade = [l.rstrip("\n") for l in linhas if l.strip() != ""]
    if not grade:
        raise ValueError("grade vazia")
    largura = len(grade[0])
    inicio = objetivo = None
    for r, linha in enumerate(grade):
        if len(linha) != largura:
            raise ValueError("grade com linhas de larguras diferentes")
        for c, ch in enumerate(linha):
            if ch not in "#.SG":
                raise ValueError(f"caractere inválido na grade: {ch!r}")
            if ch == "S":
                if inicio is not None:
                    raise ValueError("grade com mais de um S")
                inicio = (r, c)
            if ch == "G":
                if objetivo is not None:
                    raise ValueError("grade com mais de um G")
                objetivo = (r, c)
    if inicio is None or objetivo is None:
        raise ValueError("grade precisa de um S e um G")
    return grade, inicio, objetivo


def astar(grade: list[str]) -> dict:
    """A* (4 vizinhos, custo 1, heurística Manhattan). Determinístico."""
    grade, inicio, objetivo = analisar_grade(grade)
    linhas, colunas = len(grade), len(grade[0])

    def h(p: tuple[int, int]) -> int:
        return abs(p[0] - objetivo[0]) + abs(p[1] - objetivo[1])

    abertos: list[tuple[int, int, tuple[int, int]]] = [(h(inicio), 0, inicio)]
    veio_de: dict[tuple[int, int], tuple[int, int]] = {}
    g: dict[tuple[int, int], int] = {inicio: 0}
    fechados: set[tuple[int, int]] = set()
    expandidos = 0
    while abertos:
        _, gc, atual = heapq.heappop(abertos)
        if atual in fechados:
            continue
        fechados.add(atual)
        expandidos += 1
        if atual == objetivo:
            caminho = [atual]
            while caminho[-1] in veio_de:
                caminho.append(veio_de[caminho[-1]])
            caminho.reverse()
            return {"encontrado": True, "caminho": caminho,
                    "custo": gc, "expandidos": expandidos,
                    "inicio": inicio, "objetivo": objetivo}
        r, c = atual
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            viz = (r + dr, c + dc)
            if not (0 <= viz[0] < linhas and 0 <= viz[1] < colunas):
                continue
            if grade[viz[0]][viz[1]] == "#":
                continue
            novo_g = gc + 1
            if novo_g < g.get(viz, 10 ** 9):
                g[viz] = novo_g
                veio_de[viz] = atual
                heapq.heappush(abertos, (novo_g + h(viz), novo_g, viz))
    return {"encontrado": False, "caminho": [], "custo": None,
            "expandidos": expandidos, "inicio": inicio, "objetivo": objetivo}


def desenhar_rota(grade: list[str], caminho: list[tuple[int, int]]) -> list[str]:
    """Grade com o caminho marcado por '*' (S e G preservados)."""
    saida = [list(l) for l in grade]
    for r, c in caminho:
        if saida[r][c] == ".":
            saida[r][c] = "*"
    return ["".join(l) for l in saida]

# ---------------------------------------------------------------- PID simulado

def simular_pid(alvo: float = 10.0, kp: float = 3.0, ki: float = 1.5,
                kd: float = 0.2, dt: float = 0.1, passos: int = 100,
                tau: float = 1.0) -> dict:
    """PID sobre planta simulada de 1ª ordem: dy/dt = (u - y)/tau.

    Modelo de brinquedo para estudar o controlador — não é um robô real.
    """
    if dt <= 0 or passos <= 0 or tau <= 0:
        raise ValueError("dt, passos e tau devem ser positivos")
    y = 0.0
    integral = 0.0
    erro_ant = alvo - y
    serie = [y]
    for _ in range(passos):
        erro = alvo - y
        integral += erro * dt
        derivada = (erro - erro_ant) / dt
        u = kp * erro + ki * integral + kd * derivada
        y += dt * (u - y) / tau
        erro_ant = erro
        serie.append(y)
    pico = max(serie)
    # tempo de acomodação: último instante fora da faixa de ±2% do alvo
    faixa = abs(alvo) * 0.02 if alvo != 0 else 0.02
    acomodacao = 0.0
    for i, v in enumerate(serie):
        if abs(v - alvo) > faixa:
            acomodacao = (i + 1) * dt
    return {
        "alvo": alvo, "kp": kp, "ki": ki, "kd": kd, "dt": dt,
        "serie": serie, "final": serie[-1], "pico": pico,
        "sobressinal_pct": max(0.0, (pico - alvo) / alvo * 100) if alvo > 0 else 0.0,
        "erro_final": alvo - serie[-1], "acomodacao_s": acomodacao,
    }

# ---------------------------------------------------------------- demo

GRADE_DEMO = [
    "S.......",
    ".####.#.",
    "....#.#.",
    ".##.#...",
    ".#...##.",
    ".#.###..",
    "...#...G",
]

L1_DEMO, L2_DEMO = 3.0, 2.0
T1_DEMO, T2_DEMO = 35.0, -55.0
ALVO_DEMO = (3.0, 2.0)


def demo() -> dict:
    """Demonstração determinística e offline (valores fixos)."""
    pose = cinematica_direta(L1_DEMO, L2_DEMO, T1_DEMO, T2_DEMO)
    ik = cinematica_inversa(L1_DEMO, L2_DEMO, *ALVO_DEMO)
    rota = astar(GRADE_DEMO)
    pid = simular_pid()
    return {
        "rotulo": "robô simulado (modelo de brinquedo) — sem hardware",
        "braco": {"l1": L1_DEMO, "l2": L2_DEMO, "t1": T1_DEMO, "t2": T2_DEMO,
                  "cotovelo": pose.cotovelo, "ponta": pose.ponta,
                  "alcance": alcance(L1_DEMO, L2_DEMO)},
        "inversa": {"alvo": ALVO_DEMO, "angulos": ik},
        "grade": GRADE_DEMO,
        "rota": {"custo": rota["custo"], "passos": len(rota["caminho"]),
                 "expandidos": rota["expandidos"], "caminho": rota["caminho"],
                 "desenho": desenhar_rota(GRADE_DEMO, rota["caminho"])},
        "pid": {k: pid[k] for k in ("alvo", "kp", "ki", "kd", "final", "pico",
                                    "sobressinal_pct", "erro_final", "acomodacao_s")},
        "pid_serie": pid["serie"],
    }
