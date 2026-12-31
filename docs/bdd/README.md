# Carrinho e checkout · especificações BDD

A contagem pode estar certa mesmo com o produto errado. Por isso, os exemplos acompanham a seleção até o resumo e verificam o que o comprador consegue corrigir antes de confirmar.

- [Carrinho · continuidade, remoção e recuperação](carrinho.feature)
- [Checkout · confirmação, três campos obrigatórios e revisão](checkout.feature)

## Rastreabilidade

A coluna Playwright descreve as verificações presentes no [código E2E](../../tests/e2e/saucedemo.spec.ts). Os arquivos Gherkin são especificações para execução manual, sem integração com o runner. Os cinco exemplos de checkout (TC07, TC09–TC11 e TC14) foram percorridos na [sessão assistida no navegador de 21/12/2026](../sessao-checkout.md). Os três exemplos de carrinho (TC12 e TC13) seguem pendentes. A sessão não adicionou automação à suíte.

| Risco e caso | O que o Playwright verifica hoje | O que conferir manualmente |
|---|---|---|
| R06 · TC07 | Mensagem de sucesso após finalizar | Percorrer o fluxo válido e observar a confirmação |
| R05 e R09 · TC12 | TC04 e TC05 conferem contadores 1 e 2 no inventário | Voltar às compras e conferir identidade e quantidade dos dois itens |
| R05 e R09 · TC13 | TC06 remove pelo inventário e confere o contador de 1 para 0 | Remover no carrinho, navegar, conferir o item restante e recuperar uma remoção acidental |
| R07 e R09 · TC09–TC11 | Bloqueio, erro por campo, retenção dos valores, correção isolada e item/preço no resumo | Avaliar a usabilidade da mensagem e confirmar a hipótese de retenção com o produto |
| R06 e R09 · TC14 | Dois itens por nome, quantidades e preços no carrinho e resumo, subtotal, total com imposto exibido e Finish habilitado e visível | Avaliar a legibilidade da revisão antes de confirmar |
| R08 · TC08 | Ordenação crescente dos preços no inventário | Fora destas funcionalidades. Ordenação não valida o preço levado ao resumo |

[Consultar riscos](../matriz-de-riscos.md) · [Consultar casos](../casos-de-teste.md)

## Como interpretar os exemplos

Iniciar cada cenário e cada linha de Exemplos em sessão limpa. As células vazias representam campos deixados em branco. Os dados do formulário são fictícios. Anotar os preços no inventário antes de comparar os valores em centavos. No TC14, parar antes de confirmar. A soma confere a composição do total, sem presumir uma alíquota.

**Resultados esperados** conforme os casos existentes incluem bloqueio com indicação do campo, continuidade da seleção, remoção, revisão e confirmação. **Hipóteses de experiência do usuário a validar** incluem preservar os outros campos após o erro, ocultar o indicador ao esvaziar o carrinho e permitir reincluir o produto sem duplicação. Se houver diferença nessas hipóteses, registrar o comportamento e confirmar o requisito antes de classificar como defeito.

O parser oficial do Gherkin reconheceu três exemplos de carrinho e cinco de checkout. Essa validação de sintaxe não executa o navegador.
