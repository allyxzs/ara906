"""Servidor local do ARA 906 (só 127.0.0.1:9060, stdlib)."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import __version__
from .core import cinematica_direta, cinematica_inversa, demo, simular_pid
from .web import pagina

PORTA = 9060


def _demo_json() -> dict:
    d = demo()
    return {
        "rotulo": d["rotulo"],
        "braco": {**d["braco"], "cotovelo": list(d["braco"]["cotovelo"]),
                  "ponta": list(d["braco"]["ponta"]),
                  "alcance": list(d["braco"]["alcance"])},
        "inversa": {"alvo": list(d["inversa"]["alvo"]),
                    "angulos": list(d["inversa"]["angulos"])},
        "grade": d["grade"],
        "rota": {**d["rota"], "caminho": [list(p) for p in d["rota"]["caminho"]]},
        "pid": d["pid"],
    }


class Manipulador(BaseHTTPRequestHandler):
    def log_message(self, *args):  # silêncio no terminal
        pass

    def _json(self, obj, status=200):
        corpo = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        url = urlparse(self.path)
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        try:
            if url.path == "/":
                corpo = pagina().encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(corpo)))
                self.end_headers()
                self.wfile.write(corpo)
            elif url.path == "/api/health":
                self._json({"ok": True, "agente": "ara906", "versao": __version__,
                            "porta": PORTA, "rotulo": "robô simulado (brinquedo)"})
            elif url.path == "/api/demo":
                self._json(_demo_json())
            elif url.path == "/api/braco":
                pose = cinematica_direta(3.0, 2.0, float(q.get("t1", 35)),
                                         float(q.get("t2", -55)))
                self._json({"cotovelo": list(pose.cotovelo), "ponta": list(pose.ponta)})
            elif url.path == "/api/inversa":
                ang = cinematica_inversa(3.0, 2.0, float(q.get("x", 3)),
                                         float(q.get("y", 2)),
                                         q.get("cotovelo", "cima") != "baixo")
                self._json({"alcancavel": ang is not None,
                            "angulos": list(ang) if ang else None})
            elif url.path == "/api/pid":
                r = simular_pid(alvo=float(q.get("alvo", 10)),
                                kp=float(q.get("kp", 3.0)), ki=float(q.get("ki", 1.5)),
                                kd=float(q.get("kd", 0.2)))
                self._json({k: r[k] for k in ("alvo", "kp", "ki", "kd", "serie",
                                              "final", "pico", "sobressinal_pct",
                                              "erro_final", "acomodacao_s")})
            else:
                self._json({"erro": "rota não encontrada"}, 404)
        except (ValueError, KeyError) as e:
            self._json({"erro": str(e)}, 400)


def servir(porta: int = PORTA) -> None:
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)
    print(f"ARA 906 — Robótica (simulada) em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
