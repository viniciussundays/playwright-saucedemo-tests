"""Evidência de diagnóstico: resposta HTTP, log estruturado e banco independente."""
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener
from uuid import UUID

ROOT = Path(__file__).resolve().parent
CLIENTE = build_opener(ProxyHandler({}))


def pedido(ref, qtd=2, produto="Caderno"):
    return {
        "referencia": ref,
        "itens": [{"produto": produto, "quantidade": qtd, "preco_centavos": 1250}],
        "total_centavos": qtd * 1250,
    }


class DiagnosticoHTTP(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory(prefix="qa-diagnostico-test-")
        self.addCleanup(self.dir.cleanup)
        pasta = Path(self.dir.name)
        self.stdout = pasta / "startup.txt"
        self.stderr = pasta / "eventos.jsonl"
        self.requisicoes = []
        with self.stdout.open("wb") as out, self.stderr.open("wb") as err:
            self.processo = subprocess.Popen(
                [sys.executable, str(ROOT / "api_observavel.py"), "--port", "0"],
                stdout=out, stderr=err,
                env={**os.environ, "TMPDIR": str(pasta), "TEMP": str(pasta), "TMP": str(pasta)},
            )
        self.addCleanup(self.parar)
        limite = time.monotonic() + 8
        while time.monotonic() < limite:
            if self.processo.poll() is not None:
                self.fail("Falha ao iniciar API: " + self.stderr.read_text(errors="replace"))
            linhas = self.stdout.read_text(encoding="utf-8").splitlines()
            if linhas:
                inicio = json.loads(linhas[0])
                self.base = f"http://127.0.0.1:{inicio['porta']}"
                self.banco = Path(inicio["banco"])
                self.assertTrue(self.banco.is_file())
                return
            time.sleep(0.05)
        self.fail("API não iniciou em 8 segundos")

    def parar(self):
        if self.processo.poll() is None:
            self.processo.terminate()
            try:
                self.processo.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.processo.kill()
                self.processo.wait(timeout=5)

    def http(self, metodo, url, rota_log, status, erro=None, payload=None, headers=None):
        req = Request(self.base + url,
                      data=None if payload is None else json.dumps(payload).encode(),
                      method=metodo,
                      headers={"Content-Type": "application/json", **(headers or {})})
        try:
            resposta = CLIENTE.open(req, timeout=4)
        except HTTPError as exc:
            resposta = exc
        with resposta:
            self.assertEqual(resposta.status, status)
            self.assertEqual(resposta.headers.get_content_type(), "application/json")
            request_id = resposta.headers["X-Request-ID"]
            self.assertIsNotNone(request_id)
            self.assertEqual(str(UUID(request_id, version=4)), request_id)
            corpo = json.load(resposta)
        self.assertEqual(corpo.get("erro"), erro)
        self.requisicoes.append({
            "request_id": request_id, "metodo": metodo, "rota": rota_log,
            "status": status, "erro": erro,
        })
        return corpo

    def conferir_eventos(self):
        self.parar()
        bruto = self.stderr.read_text(encoding="utf-8")
        eventos = [json.loads(linha) for linha in bruto.splitlines()]
        self.assertEqual(len(eventos), len(self.requisicoes))
        ids = [e["request_id"] for e in eventos]
        self.assertEqual(len(ids), len(set(ids)), "Cada requisição deve ter identificador próprio")
        por_id = {e["request_id"]: e for e in eventos}
        for req in self.requisicoes:
            self.assertIn(req["request_id"], por_id)
            evento = por_id[req["request_id"]]
            self.assertEqual(set(evento), set(req) | {"timestamp_utc", "evento"})
            self.assertEqual(evento["evento"], "resposta_preparada")
            self.assertEqual(datetime.fromisoformat(evento["timestamp_utc"]).utcoffset(), timedelta(0))
            self.assertEqual({chave: evento[chave] for chave in req}, req)
        return bruto, eventos

    def ler_banco(self):
        # Leitura externa, em modo somente leitura após parar API.
        self.parar()
        with sqlite3.connect(self.banco.resolve().as_uri() + "?mode=ro", uri=True) as con:
            linhas = con.execute(
                "SELECT referencia, itens, total_centavos FROM pedidos ORDER BY referencia"
            ).fetchall()
        return [
            {"referencia": ref, "itens": json.loads(itens), "total_centavos": total}
            for ref, itens, total in linhas
        ]

    def evidencia(self, nome, eventos, registros):
        # Apenas massa de estudo gerada por estes testes, sem dado de cliente.
        pasta = os.environ.get("QA_EVIDENCIAS_DIR")
        if pasta:
            destino = Path(pasta)
            destino.mkdir(parents=True, exist_ok=True)
            (destino / f"{nome}.json").write_text(json.dumps({
                "contexto": "Ambiente local didático; dados sintéticos",
                "requisicoes": self.requisicoes,
                "eventos": eventos,
                "sqlite_somente_leitura": registros,
            }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    def test_reenvio_causa_conflito_e_preserva_pedido(self):
        original = pedido("LAB-01")
        variante = pedido("LAB-01", qtd=3)
        self.assertEqual(self.http("POST", "/pedidos", "/pedidos", 201, payload=original), original)
        self.assertEqual(self.http("POST", "/pedidos", "/pedidos", 409, "REFERENCIA_EXISTENTE",
                                   payload=variante), {"erro": "REFERENCIA_EXISTENTE"})
        self.assertEqual(self.http("GET", "/pedidos/LAB-01", "/pedidos/{referencia}", 200), original)
        _, eventos = self.conferir_eventos()
        registros = self.ler_banco()
        self.assertEqual(registros, [original])
        self.evidencia("conflito", eventos, registros)

    def test_dados_invalidos_e_totais_nao_vazam_no_log_nem_persistem(self):
        marcador = "MARCADOR-SINTETICO-NAO-LOGAR"
        invalido = pedido("LAB-02", qtd=0, produto=marcador)
        self.http("POST", "/pedidos", "/pedidos", 400, "DADOS_INVALIDOS", payload=invalido,
                  headers={"X-Request-ID": marcador, "Authorization": f"Bearer {marcador}"})
        inconsistente = pedido("LAB-03", produto=marcador)
        inconsistente["total_centavos"] += 1
        self.http("POST", "/pedidos", "/pedidos", 422, "TOTAL_INCONSISTENTE",
                  payload=inconsistente)
        for ref in ("LAB-02", "LAB-03"):
            self.http("GET", f"/pedidos/{ref}", "/pedidos/{referencia}", 404,
                      "PEDIDO_NAO_ENCONTRADO")
        self.http("GET", "/" + marcador, "rota_desconhecida", 404, "ROTA_INVALIDA")
        bruto, eventos = self.conferir_eventos()
        for campo in (marcador, "Authorization", "LAB-02", "LAB-03", "total_centavos", "produto"):
            self.assertNotIn(campo, bruto)
        registros = self.ler_banco()
        self.assertEqual(registros, [])
        self.evidencia("rejeicoes", eventos, registros)


if __name__ == "__main__":
    unittest.main(verbosity=2)
