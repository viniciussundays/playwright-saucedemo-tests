# Laboratório de diagnóstico de incidentes: HTTP, logs e SQLite

Exercício de estudo independente, preparado com auxílio de IA para revisão, execução e prática pelo autor. Não é experiência de observabilidade em produção, não usa gateway de pagamento real, e não altera a [API original](api.py). A variante [api_observavel.py](api_observavel.py) reutiliza as mesmas regras e acrescenta `X-Request-ID` e logs estruturados JSON para obter evidência de cada decisão da aplicação. Não usa Datadog, Kibana, Grafana, agentes de coleta ou tracing distribuído.

## O que o QA precisa investigar

| Situação | Evidência HTTP | Evento estruturado | Evidência de banco após parar API |
|---|---|---|---|
| Criar pedido LAB-01 | 201, valores corretos | status 201, rota /pedidos | Um pedido com dados originais |
| Reenviar LAB-01 com quantidade diferente e total válido | 409, REFERENCIA_EXISTENTE | status 409 e código de erro, identificador exclusivo | Mesmo pedido, sem alteração nem segunda linha |
| Consultar LAB-01 | 200, conteúdo original | status 200, rota /pedidos/{referencia} | A linha corresponde ao conteúdo |
| Dados inválidos | 400, DADOS_INVALIDOS | status 400 | Nenhum registro desta referência |
| Total inconsistente | 422, TOTAL_INCONSISTENTE | status 422 | Nenhum registro desta referência |
| Consultar as duas referências rejeitadas | 404, PEDIDO_NAO_ENCONTRADO (cada) | status 404 | Ambas ausentes |
| URL inválida | 404, ROTA_INVALIDA | status 404, rota_desconhecida | Ausência de gravações |

O teste reproduz oito requisições HTTP, cada qual com ID gerado no servidor. A busca do mesmo ID no log vincula a decisão à requisição; a consulta SQL independente confirma o estado final. Os IDs de requisição não são IDs de pedido, não representam traces distribuídos, e não devem ser reutilizados para identificar um cliente. O campo `evento: resposta_preparada` indica a decisão da aplicação, não comprova que um cliente recebeu os bytes.

## Repetir o laboratório automatizado

Pré-requisito: Python 3.10+ (sem dependências externas). Na pasta `docs/api-pedidos`:

```sh
python -m unittest -v test_diagnostico
```

São dois testes com servidor HTTP real em processos separados, portas locais livres e bancos descartáveis. O primeiro verifica conflito e integridade. O segundo verifica rejeições, ausência de persistência e ausência de marcadores sintéticos de produto, URL e cabeçalhos no log. Também valida ID único, formato de timestamp UTC e os campos da decisão. O teste falha se uma resposta não tiver ID válido ou sua decisão correspondente divergir do status e código de erro.

Para gerar os JSONs de evidência localmente (PowerShell):

```powershell
$env:QA_EVIDENCIAS_DIR = "$env:TEMP/qa-diagnostico-evidencias"
python -m unittest -v test_diagnostico
Remove-Item Env:QA_EVIDENCIAS_DIR
```

Os arquivos `conflito.json` e `rejeicoes.json` incluem os IDs observados no HTTP, eventos correspondentes e resultado do SELECT em banco somente leitura. No GitHub Actions, os mesmos JSONs são disponibilizados por 30 dias no artefato `qa-diagnostico-evidencias`, quando a execução conclui com sucesso. [Acompanhar workflow deste laboratório](../../.github/workflows/pedidos-diagnostico.yml).

## Diagnóstico manual (Windows PowerShell/Postman)

1. Em um terminal, execute `python api_observavel.py`. A API escuta apenas em `127.0.0.1:8765`; stdout informa o caminho de um banco SQLite novo e stderr mostra logs JSON. Certifique-se de que não haja outro servidor de estudo nessa porta.
2. Envie no Postman um POST para `http://127.0.0.1:8765/pedidos`, Content-Type application/json, com:

```json
{"referencia":"LAB-MANUAL-01","itens":[{"produto":"Caderno","quantidade":2,"preco_centavos":1250}],"total_centavos":2500}
```

3. Confira HTTP 201. Reenvie com a mesma referência e quantidade 3 e total 3750. Em Headers copie `X-Request-ID` do 409 e localize o mesmo ID no log. Confira status e código. Consulte GET /pedidos/LAB-MANUAL-01, espere 200 e o conteúdo original. A hipótese confirmada é conflito de referência; não se trata de cobrança financeira duplicada.
4. Encerre a API (Ctrl+C). Em um cliente SQLite, abra **o banco de estudo impresso** em modo somente leitura e execute:

```sql
SELECT referencia, itens, total_centavos
FROM pedidos
WHERE referencia = 'LAB-MANUAL-01';
```

Uma única linha com total 2500 e a quantidade inicial demonstra preservação de dados. Compare com o POST e o GET, não com uma suposição sobre a causa. Não execute consultas de alteração nem use dados ou credenciais reais. Remova o banco temporário manualmente quando o estudo terminar.

## Exemplo de encaminhamento para desenvolvimento

- Impacto: em caso de necessidade de reprocessamento do mesmo identificador, um cliente pode receber 409.
- Comportamento esperado nesta API: duplicidade rejeitada, sem alterar dados já gravados.
- Evidência: status + código de erro + ID do log; SELECT externo e GET mostram dados preservados.
- Decisão: conflito esperado, não abrir bug sem divergência da regra. Se 201 fosse retornado no reenvio ou o total fosse alterado, o impacto seria de integridade; registrar passos, resultado esperado e observado, e evidências sem informações privadas.

Limitações: apenas GET/POST tratados por esta API, não cobre erros de transporte ou parsing HTTP anteriores ao handler. Não mede disponibilidade, performance ou taxa de falhas em produção. Nenhum cabeçalho recebido, token, corpo, URL bruta ou referência é registrado por esse logger; o artefato contém apenas dados sintéticos do teste.

## Prática para entrevista

1. Reproduza o 409 e explique como distingue erro esperado de defeito.
2. Antes de executar, preveja o que GET e SELECT mostrarão após um 422.
3. Explique por que não usar o request ID enviado pelo cliente como evidência confiável e por que o log não contém o corpo da requisição.
4. Imagine dois 409 seguidos com IDs diferentes: como demonstrar que não houve duplicidade no banco? Qual perda de informação impede concluir que nenhum gateway externo cobrou?
