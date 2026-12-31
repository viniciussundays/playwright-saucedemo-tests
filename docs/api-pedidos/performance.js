// Smoke de desempenho da API didática. Não aponta para serviços externos.
import http from 'k6/http';
import { check } from 'k6';
import exec from 'k6/execution';

const BASE = 'http://127.0.0.1:8765';

export const options = {
  scenarios: {
    smoke: {
      executor: 'shared-iterations',
      vus: 3,
      iterations: 30,
      maxDuration: '30s',
    },
  },
  thresholds: {
    http_req_failed: ['rate==0'],
    checks: ['rate==1'],
    http_req_duration: ['p(95)<500'],
    'http_req_duration{operacao:criar}': ['p(95)<500'],
    'http_req_duration{operacao:consultar}': ['p(95)<500'],
    iterations: ['count==30'],
    http_reqs: ['count==60'],
  },
};

function corpoIgual(resposta, pedido) {
  try {
    const corpo = resposta.json();
    return corpo.referencia === pedido.referencia &&
      corpo.total_centavos === pedido.total_centavos &&
      Array.isArray(corpo.itens) && corpo.itens.length === pedido.itens.length &&
      corpo.itens[0].produto === pedido.itens[0].produto &&
      corpo.itens[0].quantidade === pedido.itens[0].quantidade &&
      corpo.itens[0].preco_centavos === pedido.itens[0].preco_centavos;
  } catch (_) {
    return false;
  }
}

export default function () {
  const ref = 'PERF-' + exec.scenario.iterationInTest;
  const pedido = {
    referencia: ref,
    itens: [{ produto: 'Bloco', quantidade: 2, preco_centavos: 100 }],
    total_centavos: 200,
  };
  const criacao = http.post(BASE + '/pedidos', JSON.stringify(pedido), {
    headers: { 'Content-Type': 'application/json' },
    tags: { name: 'POST /pedidos', operacao: 'criar' },
    timeout: '5s',
  });
  check(criacao, {
    'POST retorna 201': r => r.status === 201,
    'POST mantém dados exatos': r => corpoIgual(r, pedido),
  });

  const consulta = http.get(BASE + '/pedidos/' + ref, {
    tags: { name: 'GET /pedidos/{referencia}', operacao: 'consultar' },
    timeout: '5s',
  });
  check(consulta, {
    'GET retorna 200': r => r.status === 200,
    'GET mantém dados exatos': r => corpoIgual(r, pedido),
  });
}
