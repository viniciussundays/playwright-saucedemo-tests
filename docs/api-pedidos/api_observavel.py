"""Variante didática com diagnóstico de requisições; não altera a API original."""
import argparse
import json
import re
import sqlite3
import sys
import tempfile
from datetime import datetime, timezone
from http.server import HTTPServer
from pathlib import Path
from uuid import uuid4

import api


class PedidosObservaveis(api.Pedidos):
    def responder(self, status, dados):
        self.request_id = str(uuid4())
        if self.path == "/pedidos" and self.command == "POST":
            rota = "/pedidos"
        elif self.command == "GET" and re.fullmatch(r"/pedidos/[a-zA-Z0-9-]{1,64}", self.path):
            rota = "/pedidos/{referencia}"
        else:
            rota = "rota_desconhecida"
        # Evento de decisão da aplicação, antes do envio HTTP. Não prova entrega ao cliente.
        evento = {
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "evento": "resposta_preparada",
            "request_id": self.request_id,
            "metodo": self.command,
            "rota": rota,
            "status": status,
            "erro": dados.get("erro"),
        }
        # Nunca registrar corpo, cabeçalhos recebidos, URL bruta ou referência do pedido.
        print(json.dumps(evento, ensure_ascii=True), file=sys.stderr, flush=True)
        super().responder(status, dados)

    def end_headers(self):
        if hasattr(self, "request_id"):
            self.send_header("X-Request-ID", self.request_id)
        super().end_headers()

    def log_message(self, format, *args):
        # Desativa o log padrão que incluiria a linha HTTP com a URL bruta.
        # As chamadas tratadas por responder() emitem o log estruturado acima.
        pass


def executar(porta):
    with HTTPServer(("127.0.0.1", porta), PedidosObservaveis) as servidor:
        arquivo = Path(tempfile.mkdtemp(prefix="qa-diagnostico-")) / "pedidos.sqlite3"
        api.banco = sqlite3.connect(arquivo)
        api.banco.execute("""CREATE TABLE pedidos (
            referencia TEXT PRIMARY KEY, itens TEXT NOT NULL, total_centavos INTEGER NOT NULL
        )""")
        print(json.dumps({"porta": servidor.server_port, "banco": str(arquivo)}), flush=True)
        try:
            servidor.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            api.banco.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765, help="0 seleciona uma porta livre")
    executar(parser.parse_args().port)
