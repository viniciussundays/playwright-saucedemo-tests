# Matriz de testes · total e persistência de pedidos

[Importar a coleção complementar](matriz.postman_collection.json) · [Consultar a API](api.py) · [Ver a conferência SQLite](../../.github/workflows/matriz-pedidos.yml)

**Regra.** O total em centavos deve ser igual à soma de quantidade × preço unitário. Cada caso usa um item fictício (Bloco) para isolar a variável. A [coleção original](pedidos.postman_collection.json) cobre a soma de dois produtos.

## Partições de equivalência e limites

- **Quantidade** — Inteiro de 1 a 1.000.000.000, inclusive. As partições inválidas são abaixo do mínimo, acima do máximo e tipo incorreto. P01, P03 e P04 usam 0, 1 e 2. P08–P10 mantêm preço e total em zero para variar apenas a quantidade.
- **Total** — Com quantidade 2 e preço 100, o valor de referência é 200. P06, P04 e P07 testam, respectivamente, um centavo abaixo, o valor exato e um centavo acima. Isso isola a regra de negócio dos erros de estrutura.
- **Escopo** — Preço e total aceitam inteiros de 0 a 1.000.000.000. O zero é usado como controle. Esta matriz não esgota os limites desses dois campos, duplicidade de referência, rotas inválidas ou concorrência.

## Tabela de decisão

Pré-condição de cada coluna: referência nova, formada pelo ID e um GUID. A estrutura e os outros campos permanecem válidos. A igualdade nas colunas de dados inválidos descreve a massa construída, sem supor que o servidor faça o cálculo antes da validação.

| Condição ou ação | D1 | D2 | D3 | D4 |
|---|---|---|---|---|
| Dados válidos? | Não | Não | Sim | Sim |
| Total igual ao calculado? | Sim | Não | Não | Sim |
| POST | 400 | 400 | 422 | 201 |
| Erro | DADOS_INVALIDOS | DADOS_INVALIDOS | TOTAL_INCONSISTENTE | Nenhum |
| GET pela referência | 404 | 404 | 404 | 200 |
| Gravar? | Não | Não | Não | Sim |
| Casos | P01, P10 | P02 | P06, P07 | P03, P04, P08, P09 |

P01 e P02 diferem só no total. Ambos devem falhar na validação dos dados. P05 é a variante D1-T da rejeição estrutural, com igualdade **não aplicável** porque a quantidade é texto. Nenhuma conversão de tipo é presumida.

## Execução de 22/12/2026

[Log do GitHub Actions](https://github.com/viniciussundays/playwright-saucedemo-tests/actions/runs/51178673633) · [Revisão executada](https://github.com/viniciussundays/playwright-saucedemo-tests/commit/9b5d011cadcc90646e789a4506d2102fb6f6c807)

Postman CLI 1.104.0 em Ubuntu 24.04, coleção local sem login, API em loopback. **10 casos, 20 requisições, 60 verificações, zero falhas.** Preço e total em centavos. Cada par de respostas segue a ordem POST / GET.

| ID | Decisão e técnica | Quantidade | Preço | Total | Esperado | Observado | SQLite | Status |
|---|---|---:|---:|---:|---|---|---|---|
| P01 | D1 · mínimo − 1 | 0 | 100 | 0 | 400 / 404 | 400 / 404 | Ausente | Passou |
| P02 | D2 · precedência | 0 | 100 | 1 | 400 / 404 | 400 / 404 | Ausente | Passou |
| P03 | D4 · mínimo | 1 | 100 | 100 | 201 / 200 | 201 / 200 | Dados exatos | Passou |
| P04 | D4 · mínimo + 1 e total exato | 2 | 100 | 200 | 201 / 200 | 201 / 200 | Dados exatos | Passou |
| P05 | D1-T · tipo inválido | "2" | 100 | 200 | 400 / 404 | 400 / 404 | Ausente | Passou |
| P06 | D3 · total − 1 | 2 | 100 | 199 | 422 / 404 | 422 / 404 | Ausente | Passou |
| P07 | D3 · total + 1 | 2 | 100 | 201 | 422 / 404 | 422 / 404 | Ausente | Passou |
| P08 | D4 · máximo − 1 | 999999999 | 0 | 0 | 201 / 200 | 201 / 200 | Dados exatos | Passou |
| P09 | D4 · máximo | 1000000000 | 0 | 0 | 201 / 200 | 201 / 200 | Dados exatos | Passou |
| P10 | D1 · máximo + 1 | 1000000001 | 0 | 0 | 400 / 404 | 400 / 404 | Ausente | Passou |

As três verificações por resposta cobriram status HTTP, JSON e conteúdo. Os POSTs 400 retornaram `DADOS_INVALIDOS` e os 422 retornaram `TOTAL_INCONSISTENTE`. Cada GET 404 retornou `PEDIDO_NAO_ENCONTRADO`, distinguindo ausência de `ROTA_INVALIDA`. Nas respostas 201 e 200, a comparação integral incluiu referência, produto, quantidade, preço e total.

Após encerrar a API, outro processo abriu o arquivo SQLite em modo somente leitura. A consulta `SELECT referencia, itens, total_centavos FROM pedidos` foi confrontada com as dez referências distintas dos GETs e os corpos de entrada. Só P03, P04, P08 e P09 estavam gravados, com dados exatos. O resultado de P02 confirma a precedência do erro estrutural mesmo quando o total também diverge.

## Repetição

Na pasta do exercício, inicie a API com `python3 api.py`. Em outro terminal na mesma pasta, com o Postman CLI instalado e sem login, execute:

```sh
postman collection run ./matriz.postman_collection.json
```

Alternativamente, importe o JSON no Postman Desktop e execute a coleção inteira na ordem original, uma iteração, sem arquivo de dados ou ambiente. O script anterior ao POST gera a referência usada pelo GET seguinte. Os nomes das requisições codificam ID, método e status esperado para o script comum. A verificação independente do SQLite é uma etapa separada do workflow, fora das 60 verificações do CLI.
