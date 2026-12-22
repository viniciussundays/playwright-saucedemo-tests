"""API didática de pedidos. Cada inicialização cria um banco exclusivo."""
import json
import re
import sqlite3
import tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


def inteiro(valor, minimo):
    return type(valor) is int and minimo <= valor <= 1_000_000_000


def valido(pedido):
    if not isinstance(pedido, dict) or set(pedido) != {"referencia", "itens", "total_centavos"}:
        return False
    ref, itens = pedido["referencia"], pedido["itens"]
    if not isinstance(ref, str) or not re.fullmatch(r"[a-zA-Z0-9-]{1,64}", ref):
        return False
    if not inteiro(pedido["total_centavos"], 0) or not isinstance(itens, list) or not itens:
        return False
    return all(
        isinstance(item, dict)
        and set(item) == {"produto", "quantidade", "preco_centavos"}
        and isinstance(item["produto"], str) and item["produto"].strip()
        and inteiro(item["quantidade"], 1)
        and inteiro(item["preco_centavos"], 0)
        for item in itens
    )


class Pedidos(BaseHTTPRequestHandler):
    def responder(self, status, dados):
        corpo = json.dumps(dados).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_POST(self):
        if self.path != "/pedidos":
            return self.responder(404, {"erro": "ROTA_INVALIDA"})
        try:
            tamanho = int(self.headers.get("Content-Length", "0"))
            if not 0 < tamanho <= 16384:
                raise ValueError
            pedido = json.loads(self.rfile.read(tamanho))
            if not valido(pedido):
                raise ValueError
        except (ValueError, RecursionError):
            return self.responder(400, {"erro": "DADOS_INVALIDOS"})

        soma = sum(i["quantidade"] * i["preco_centavos"] for i in pedido["itens"])
        if soma != pedido["total_centavos"]:
            return self.responder(422, {"erro": "TOTAL_INCONSISTENTE"})

        try:
            with banco:
                banco.execute(
                    "INSERT INTO pedidos (referencia, itens, total_centavos) VALUES (?, ?, ?)",
                    (pedido["referencia"], json.dumps(pedido["itens"]), soma),
                )
        except sqlite3.IntegrityError:
            return self.responder(409, {"erro": "REFERENCIA_EXISTENTE"})
        self.responder(201, pedido)

    def do_GET(self):
        rota = re.fullmatch(r"/pedidos/([a-zA-Z0-9-]{1,64})", self.path)
        if not rota:
            return self.responder(404, {"erro": "ROTA_INVALIDA"})
        linha = banco.execute(
            "SELECT referencia, itens, total_centavos FROM pedidos WHERE referencia = ?",
            (rota[1],),
        ).fetchone()
        if linha is None:
            return self.responder(404, {"erro": "PEDIDO_NAO_ENCONTRADO"})
        self.responder(200, {
            "referencia": linha[0], "itens": json.loads(linha[1]), "total_centavos": linha[2]
        })


if __name__ == "__main__":
    with HTTPServer(("127.0.0.1", 8765), Pedidos) as servidor:
        arquivo = Path(tempfile.mkdtemp(prefix="qa-pedidos-")) / "pedidos.sqlite3"
        banco = sqlite3.connect(arquivo)
        banco.execute("""CREATE TABLE pedidos (
            referencia TEXT PRIMARY KEY, itens TEXT NOT NULL, total_centavos INTEGER NOT NULL
        )""")
        print(arquivo, flush=True)
        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            banco.close()
