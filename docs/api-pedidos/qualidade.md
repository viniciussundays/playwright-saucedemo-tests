# Duplicidade, contrato HTTP e smoke de desempenho da API de pedidos

Complemento didático à [matriz de valores e decisão](matriz.md). Esta etapa foi implementada com auxílio de IA e requer revisão e prática do autor para discussão em entrevistas. Não altera a API original, não usa sistemas de pagamentos reais e não integra SauceDemo ou JSONPlaceholder.

## Duplicidade de referência (regressão de integridade)

| Passo | Entrada | Resultado esperado |
|---|---|---|
| 1 | POST, referência DUP-01, 2 cadernos × 1250 | 201, dados originais |
| 2 | POST idêntico | 409, REFERENCIA_EXISTENTE |
| 3 | GET DUP-01 | 200, dados originais |
| 4 | POST mesma referência, 3 cadernos × 1250 (total válido) | 409, REFERENCIA_EXISTENTE |
| 5 | GET DUP-01 | 200, dados originais |
| 6 | SELECT após encerrar o processo da API | Uma linha, exatamente os dados do passo 1 |

A chave primária impede duas linhas com a mesma referência. O teste distingue rejeição de duplicata de idempotência que retorna sucesso sem recriação. Não há um gateway, cobrança real, verificação de transação financeira ou concorrência de POST com a mesma referência.

## Contrato do provedor HTTP

O arquivo [contrato-pedidos.json](contrato-pedidos.json) fixa os schemas de resposta esperados por status. Ele não é derivado da implementação em execução. A suíte [test_http.py](test_http.py) verifica os status, Content-Type e estrutura JSON com Draft 2020-12, inclusive campos obrigatórios, tipos e ausência de campos adicionais; também compara os valores de negócio e os códigos de erro. Cobre 200, 201, 400, 404, 409 e 422. O processo de verificação do SQLite é independente da API.

Trata-se de validação de contrato do provedor em JSON Schema, não de contrato dirigido por consumidor (Pact), versionamento OpenAPI completo, ou teste de integração com um consumidor externo.

### Repetir localmente

Com Python 3.10+ e a porta 8765 livre, abra um terminal nesta pasta (não inicie api.py manualmente para estes testes):

```sh
python -m pip install jsonschema==4.23.0
python -m unittest -v test_http
```

No Windows, use `py -3` se esse for o comando disponível. Cada teste inicializa seu próprio servidor e seu banco temporário, verifica HTTP, encerra a API e lê SQLite em modo somente leitura. Um teste anterior não deixa massa de dados para o próximo.

## Smoke de desempenho com k6

[performance.js](performance.js) estabelece carga pequena e determinada: 3 usuários virtuais compartilham 30 iterações; cada iteração cria e consulta um pedido exclusivo. O script usa somente 127.0.0.1:8765, sem parâmetro de destino remoto. Cada execução requer uma nova inicialização da API.

| Métrica | Critério proposto para o estudo |
|---|---|
| Requisições | 60 (30 POST e 30 GET) |
| Iterações | 30 |
| Falhas HTTP | 0% |
| Checks de status e conteúdo | 100% |
| Duração p95 global e por operação | < 500 ms |

O limite de 500 ms é um critério didático, não SLA de negócio. A API é um servidor Python simples e sequencial, em loopback; esta carga não prova escalabilidade, capacidade, latência de rede ou desempenho de produção. Não execute contra SauceDemo ou qualquer terceiro.

Com k6 instalado, inicie `python api.py` em um terminal e, em outro:

```sh
k6 run --summary-export performance.json performance.js
```

Encerre a API, abra o arquivo SQLite informado pelo processo e confira a contagem e a integridade dos registros. O [workflow](../../.github/workflows/pedidos-qualidade.yml) automatiza execução contra banco novo, comparação com as 30 referências esperadas e publicação temporária de resumo JSON e log HTTP. O teste reprova se um threshold não for atingido.

## Evidência de execução · 31/12/2026

A [revisão testada](https://github.com/viniciussundays/playwright-saucedemo-tests/commit/6f7a7e7dbb7a68d94ed195ac7034e48b58499293) foi executada no Ubuntu 24.04 pelo GitHub Actions, com os jobs contrato e desempenho aprovados na [execução 52973302749](https://github.com/viniciussundays/playwright-saucedemo-tests/actions/runs/52973302749). Os dois testes HTTP/SQLite passaram em 0,222 s, incluindo verificação de schema por status e preservação do pedido após dois conflitos.

| Métrica k6 v0.57.0 | Observado |
|---|---:|
| Usuários virtuais | 3 |
| Iterações concluídas | 30 |
| Requisições | 60 |
| Checks | 120/120 (100%) |
| Falhas HTTP | 0/60 (0%) |
| p95 global | 16,76 ms |
| p95 POST | 36,32 ms |
| p95 GET | 2,73 ms |

Todos os thresholds propostos foram atendidos. O SQLite aberto em modo leitura após encerrar a API continha 30 referências distintas com os valores exatos. O [artefato k6-performance-summary](https://github.com/viniciussundays/playwright-saucedemo-tests/actions/runs/52973302749/artifacts/18332693050) reúne resumo e log HTTP (retenção de 30 dias). As medições são apenas do smoke curto e local, não SLA ou benchmark de produção.

Na mesma revisão, a [execução Playwright 52973302634](https://github.com/viniciussundays/playwright-saucedemo-tests/actions/runs/52973302634) concluiu 16/16 testes (12 E2E no Chromium e quatro API JSONPlaceholder), incluindo TC09–TC11, em 11,0 s. [Relatório HTML](https://github.com/viniciussundays/playwright-saucedemo-tests/actions/runs/52973302634/artifacts/18333451233) disponível por 30 dias. Essas suítes são independentes. Não somar seus números aos dez casos da matriz Postman como se fossem a mesma execução.

[Consultar novas execuções de pedidos](https://github.com/viniciussundays/playwright-saucedemo-tests/actions/workflows/pedidos-qualidade.yml). Não confundir estes resultados com experiência profissional.
