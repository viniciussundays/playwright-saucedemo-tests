# SQL para QA · conferência de pedidos

[Executar o exercício de PostgreSQL](pedidos.sql) com seis pedidos fictícios. O modelo é independente do SauceDemo. Todos os dados são gerados no próprio script.

## Como repetir

Em uma conexão nova com um banco local de estudos que permita tabelas temporárias, execute o arquivo inteiro em uma única sessão. Pelo terminal, na pasta deste arquivo, use o comando abaixo com uma conexão local já configurada.

```sh
psql -X -v ON_ERROR_STOP=1 -f pedidos.sql
```

Também é possível executar como script no editor SQL. Comece sem transação aberta. O arquivo inicia uma transação, cria tabelas temporárias e encerra com `ROLLBACK`. Se o editor interromper a execução por erro, desfaça a transação antes de repetir.

## O que procurar nos resultados

Os preços usam `numeric(12,2)`. Neste modelo não há frete, imposto ou desconto. O total deve corresponder aos itens. Um pedido marcado como pago deve ter o mesmo valor em pagamentos aprovados. Uma tentativa recusada não compõe o valor recebido.

| Consulta | Pergunta | Resultado esperado |
|---|---|---|
| 1 | Quais pedidos pagos são de março de 2026? | 101, 103, 104 e 105. Inclui 1º e 31 de março e exclui 106, de 1º de abril |
| 2 | O que o Cliente Alfa comprou no pedido 101? | Dois cadernos de 15,00 e um estojo de 20,00. Subtotais de 30,00 e 20,00 |
| 3 | Quanto foi registrado por status em toda a base? | 5 pagos somam 138,00 e 1 pendente soma 12,50. São valores declarados, não o caixa recebido |
| 4 | Quais pedidos não têm itens ou tentativas de pagamento? | 102 e 106 sem pagamentos, 103 sem itens. A ausência é aceitável no pendente 102 |
| 5 | Onde a soma dos itens ou o valor aprovado diverge do registro? | 103, 104, 105 e 106, detalhados abaixo |

### Como interpretar a consulta 5

| Pedido | Registrado | Itens | Aprovado | Diagnóstico |
|---|---:|---:|---:|---|
| 103 | 20,00 | ausentes | 20,00 | Pagamento sem itens, diferença de −20,00 nos itens |
| 104 | 40,00 | 30,00 | 40,00 | Registro supera os itens em 10,00 |
| 105 | 18,00 | 18,00 | 15,00 | Faltam 3,00 no pagamento |
| 106 | 10,00 | 10,00 | ausente | Marcado como pago sem recebimento |

As diferenças são o valor apurado menos o registrado. A consulta conserva `NULL` para indicar ausência e usa zero no cálculo da diferença.

**Controle contra dupla contagem.** O pedido 101 tem duas linhas de itens, dois pagamentos aprovados e uma tentativa recusada. Juntar os itens diretamente aos dois pagamentos aprovados formaria quatro linhas e duplicaria as somas. Cada conjunto é agregado por pedido antes do cruzamento. Os dois totais ficam em 50,00 e o pedido não aparece nas divergências. O 102 também fica fora porque ainda está pendente.

**Verificação local.** O script foi executado duas vezes consecutivas na mesma sessão isolada do PostgreSQL 17.4 em modo de usuário único. As cinco consultas retornaram os mesmos resultados nas duas passagens, de acordo com as tabelas acima.
