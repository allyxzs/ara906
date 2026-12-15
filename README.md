# ARA 906 — Robótica

![Demonstração do Robótica](assets/demo.gif)

<img src="assets/logo.svg" width="96" align="left" alt="Logo do ARA 906">

**Percepção, planejamento e controle de robôs — na bancada da oficina.**

O ARA 906 reúne os três clássicos da robótica num agente local e privado:
**cinemática** de um braço articulado de 2 elos (direta e inversa),
**planejamento de rota A\*** numa grade de obstáculos e **controle PID**
discreto. Tudo roda na sua máquina, só com a biblioteca padrão do Python.

> ⚠️ **Robô simulado (modelo de brinquedo).** Não há hardware, sensor nem
> atuador real aqui: o braço é geometria planar, a grade é um tabuleiro e a
> planta do PID é uma equação de primeira ordem. É um laboratório honesto
> para estudar os algoritmos — sem fingir um robô de verdade.

![Bancada de oficina do ARA 906](assets/print.png)

## O que ele faz

- **Cinemática direta**: dados os ângulos θ₁ (ombro) e θ₂ (cotovelo) e os
  comprimentos L1/L2, devolve a posição do cotovelo e da ponta.
- **Cinemática inversa**: dado o alvo (x, y), devolve os ângulos — cotovelo
  para cima ou para baixo — ou avisa que o alvo está fora do alcance
  (anel entre |L1−L2| e L1+L2).
- **A\* em grade**: lê um mapa de texto (`#` parede, `.` livre, `S` início,
  `G` objetivo), acha a rota de custo ótimo com heurística Manhattan e
  desenha o caminho.
- **PID simulado**: Kp/Ki/Kd sobre a planta `dy/dt = (u − y)/τ`, com pico,
  sobressinal, erro final e tempo de acomodação (±2% do alvo).

## Exemplos reais (demo offline, valores conferidos)

A demo é determinística e não usa rede:

| Peça | Entrada | Resultado |
|---|---|---|
| Braço | L1=3, L2=2, θ₁=35°, θ₂=−55° | cotovelo (2,457; 1,721), ponta **(4,337; 1,037)**, alcance 1..5 |
| Inversa | alvo (3, 2) | θ₁=**0,00°**, θ₂=**90,00°** (cotovelo para cima) |
| A\* | grade 7×8 de `exemplo/grade.txt` | custo ótimo **13** (14 células, 32 nós expandidos) |
| PID | alvo 10, Kp=3, Ki=1,5, Kd=0,2 | final **9,976**, pico 9,976, sobressinal 0,0%, acomoda em **5,0 s** |

![Gráfico do PID e da rota A*](assets/grafico.svg)

## Como rodar

Só Python 3.10+ da biblioteca padrão — nenhuma dependência.

```bash
./bin/ara906 demo                              # demonstração offline
./bin/ara906 braco --t1 35 --t2 -55            # cinemática direta
./bin/ara906 braco --alvo 3 2                  # cinemática inversa
./bin/ara906 braco --alvo 3 2 --cotovelo-baixo # outra solução
./bin/ara906 rota exemplo/grade.txt            # A* na sua grade
./bin/ara906 pid --kp 3 --ki 1.5 --kd 0.2      # PID simulado
./bin/ara906 grafico                           # regenera assets/grafico.svg
./bin/ara906 serve                             # http://127.0.0.1:9060
```

## Interface web

Em `http://127.0.0.1:9060` (só localhost) fica a **bancada de oficina**:
painel perfurado de madeira, fichas de papel presas com o braço articulado
(mova os controles deslizantes das juntas), a grade de obstáculos com o
robô andando a rota A\* e os botões giratórios do PID (Kp/Ki/Kd) com a
curva de resposta ao vivo. O aviso de “robô simulado” fica pregado no topo.

## API JSON

| Rota | O que faz |
|---|---|
| `GET /api/health` | saúde do agente |
| `GET /api/demo` | todos os valores da demo |
| `GET /api/braco?t1=35&t2=-55` | cotovelo e ponta |
| `GET /api/inversa?x=3&y=2&cotovelo=cima` | ângulos ou `alcancavel: false` |
| `GET /api/pid?kp=3&ki=1.5&kd=0.2&alvo=10` | série e métricas do PID |

## Testes

```bash
make test    # unittest: cinemática, A*, PID, CLI, gráfico e servidor
make check   # testes + grafico.svg byte a byte + demo
```

## Privacidade

Local e privado: nada sai da máquina, sem nuvem, sem CDN, sem telemetria.
O servidor escuta só em `127.0.0.1:9060`.

## Licença

MIT — veja [LICENSE](LICENSE). Copyright (c) 2026 allyxzs.
