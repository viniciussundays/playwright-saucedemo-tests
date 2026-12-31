"""Testes HTTP da API didática e conferência independente do SQLite."""
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, build_opener, ProxyHandler

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent
BASE = "http://127.0.0.1:8765"
CONTRATO = json.loads((ROOT / "contrato-pedidos.json").read_text(encoding="utf-8"))
CLIENTE = build_opener(ProxyHandler({}))


def pedido(ref, qtd=2, preco=1250):
    return {
        "referencia": ref,
        "itens": [{"produto": "Caderno", "quantidade": qtd, "preco_centavos": preco}],
        "total_centavos": qtd * preco,
    }


class PedidosHTTP(unittest.TestCase):
    def setUp(self):
        # Servidor real em processo separado, dados descartáveis e sem reuso de banco.
        self.dir = tempfile.TemporaryDirectory(prefix="qa-http-")
        self.addCleanup(self.dir.cleanup)
        temp = Path(self.dir.name)
        self.stdout = temp / "banco.txt"
        self.stderr = temp / "http.log"
        with self.stdout.open("wb") as out, self.stderr.open("wb") as err:
            self.processo = subprocess.Popen(
                [sys.executable, str(ROOT / "api.py")],
                stdout=out, stderr=err,
                env={**os.environ, "TMPDIR": str(temp), "TEMP": str(temp), "TMP": str(temp)},
            )
        self.addCleanup(self.parar_api)
        limite = time.monotonic() + 8
        while time.monotonic() < limite:
            if self.processo.poll() is not None:
                self.fail("API não iniciou: " + self.stderr.read_text(errors="replace"))
            caminho = self.stdout.read_text().strip()
            if caminho:
                self.banco = Path(caminho)
                self.assertTrue(self.banco.is_file())
                return
            time.sleep(0.05)
        self.fail("API não ficou pronta em 8 segundos")

    def parar_api(self):
        if self.processo.poll() is None:
            self.processo.terminate()
            try:
                self.processo.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.processo.kill()
                self.processo.wait(timeout=5)

    def http(self, metodo, rota, esperado, payload=None):
        dados = None if payload is None else json.dumps(payload).encode()
        requisicao = Request(BASE + rota, data=dados, method=metodo,
                             headers={"Content-Type": "application/json"})
        try:
            resposta = CLIENTE.open(requisicao, timeout=4)
        except HTTPError as erro:
            resposta = erro
        with resposta:
            self.assertEqual(resposta.status, esperado)
            self.assertEqual(resposta.headers.get_content_type(), "application/json")
            corpo = json.load(resposta)
        chave = str(esperado)
        Draft202012Validator(CONTRATO[chave]).validate(corpo)
        return corpo

    def ler_banco(self):
        self.parar_api()
        with sqlite3.connect(self.banco.resolve().as_uri() + "?mode=ro", uri=True) as con:
            linhas = con.execute(
                "SELECT referencia, itens, total_centavos FROM pedidos ORDER BY referencia"
            ).fetchall()
        return [{"referencia": ref, "itens": json.loads(itens), "total_centavos": total}
                for ref, itens, total in linhas]

    def test_duplicidade_mesmo_e_diferente_payload(self):
        original = pedido("DUP-01")
        alterado = pedido("DUP-01", qtd=3)
        self.assertEqual(self.http("POST", "/pedidos", 201, original), original)

        # Reenvio idêntico e reenvio com alteração de quantidade/total válidos.
        for variante in (original, alterado):
            with self.subTest(payload=variante):
                erro = self.http("POST", "/pedidos", 409, variante)
                self.assertEqual(erro, {"erro": "REFERENCIA_EXISTENTE"})
                self.assertEqual(self.http("GET", "/pedidos/DUP-01", 200), original)

        # Uma única linha e todos os dados originais preservados após os dois conflitos.
        self.assertEqual(self.ler_banco(), [original])

    def test_contrato_sucesso_e_erros(self):
        original = pedido("CONTRATO-OK")
        self.assertEqual(self.http("POST", "/pedidos", 201, original), original)
        self.assertEqual(self.http("GET", "/pedidos/CONTRATO-OK", 200), original)
        invalido = pedido("CONTRATO-INVALIDO", qtd=0)
        self.assertEqual(self.http("POST", "/pedidos", 400, invalido),
                         {"erro": "DADOS_INVALIDOS"})
        inconsistente = pedido("CONTRATO-TOTAL")
        inconsistente["total_centavos"] += 1
        self.assertEqual(self.http("POST", "/pedidos", 422, inconsistente),
                         {"erro": "TOTAL_INCONSISTENTE"})
        for ref in ("CONTRATO-INVALIDO", "CONTRATO-TOTAL"):
            self.assertEqual(self.http("GET", "/pedidos/" + ref, 404),
                             {"erro": "PEDIDO_NAO_ENCONTRADO"})
        self.assertEqual(self.http("GET", "/rota-inexistente", 404),
                         {"erro": "ROTA_INVALIDA"})
        self.assertEqual(self.ler_banco(), [original])


if __name__ == "__main__":
    unittest.main(verbosity=2)
