# Pedidos · regra de total e persistência

[Importar a coleção Postman v2.1](pedidos.postman_collection.json) · [API em Python](api.py) · [Verificação independente](../../.github/workflows/pedidos-newman.yml)

Este exercício usa uma API própria em `127.0.0.1:8765` e SQLite. O SauceDemo e o JSONPlaceholder não participam do fluxo. A referência identifica o pedido tanto na URL de consulta quanto na chave primária do banco.

## Matriz complementar de limites e decisões

[Consultar os dez casos e resultados](matriz.md) · [Importar a coleção complementar](matriz.postman_collection.json)

A matriz usa o Postman CLI e verifica a precedência das regras, os limites da quantidade e a persistência. As instruções abaixo continuam valendo para a coleção original com Newman.

## Evolução: duplicidade, contrato e desempenho

[Consultar casos, critérios e reprodução da suíte HTTP, JSON Schema e smoke k6](qualidade.md). A coleção original e a matriz de dez casos permanecem inalteradas e seus resultados históricos devem ser apresentados separadamente.

## Laboratório complementar de diagnóstico

[Correlacionar respostas HTTP e logs JSON, verificar persistência em SQLite e testar ausência de dados sensíveis no log](diagnostico.md). Usa uma variante independente da API; não altera as coleções existentes.

## O que a coleção verifica

Dois cadernos de 1.250 centavos e três canetas de 175 centavos somam **3.025 centavos**. O segundo pedido muda a referência e informa um centavo a mais. Cada POST gera uma referência nova e o GET seguinte usa essa mesma referência.

| Ordem | Ação | Resultado esperado |
|---|---|---|
| 1 | POST /pedidos com 3.025 | 201, contrato JSON, referência, produtos, quantidades, preços e total corretos |
| 2 | GET /pedidos/{referencia} | 200 e os mesmos dados lidos do SQLite |
| 3 | POST /pedidos com 3.026 | 422 e `TOTAL_INCONSISTENTE` |
| 4 | GET pela referência recusada | 404 e `PEDIDO_NAO_ENCONTRADO` |

O código de erro distingue pedido ausente de rota inválida. Cada rodada deve concluir quatro requisições e 18 verificações sem falha.

## Como repetir

1. Com Python 3.10 ou superior, abra um terminal em `docs/api-pedidos` e execute `python3 api.py`. No Windows com o Python Launcher, o comando equivalente é `py -3 api.py`. A API imprime o caminho do arquivo SQLite exclusivo dessa inicialização. Mantenha o serviço ativo entre rodadas.
2. No Postman Desktop, use **Import** e selecione o JSON desta pasta. Em **Run collection**, mantenha as quatro requisições na ordem original e execute uma iteração. Não é necessário configurar ambiente.
3. Para repetir pela linha de comando, use Node.js 22 com npm em outro terminal na mesma pasta. A primeira execução do npx requer acesso ao registro npm.

```sh
npx --yes newman@6.2.1 run pedidos.postman_collection.json
```

Encerre a API com Ctrl+C. Cada nova inicialização cria outro banco em uma pasta temporária. Para inspecionar o arquivo anterior em um cliente SQLite, abra o caminho impresso e consulte os registros em modo de leitura.

```sql
SELECT referencia, itens, total_centavos FROM pedidos ORDER BY referencia;
```

## Evidência de execução

Na [execução do GitHub Actions](https://github.com/viniciussundays/playwright-saucedemo-tests/actions/runs/50943757115) da [revisão testada](https://github.com/viniciussundays/playwright-saucedemo-tests/commit/2d3c8b0ef6e783d1cd23f3f8a9170f727eb10806), o Newman 6.2.1 rodou duas vezes contra a mesma API local no Ubuntu 24.04. Cada rodada retornou 201, 200, 422 e 404, nessa ordem. Foram **8 requisições, 36 verificações e nenhuma falha** no total.

Após encerrar a API, um processo Python separado abriu o arquivo SQLite em modo somente leitura. Das quatro referências distintas dos GETs, só as duas válidas estavam gravadas. Ambas tinham os dois itens completos e total de 3.025 centavos. Nenhuma referência recusada estava na tabela.
