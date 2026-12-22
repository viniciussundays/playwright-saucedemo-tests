# Checkout do SauceDemo · sessão de 21/12/2026

**Resultado** — As execuções finais de TC07, TC09, TC10, TC11 e TC14 atenderam aos critérios verificados. O relato de retorno ao login ao abrir o carrinho permanece **inconclusivo**. A primeira recomendação de regressão é o **TC14**, que confere o que o comprador vê antes de confirmar.

## Retorno ao login ao abrir o carrinho · achado inconclusivo

**Esperado.** Após adicionar um produto no inventário e clicar no ícone do carrinho, o comprador deveria ver o item selecionado na mesma sessão.

**Relato de acompanhamento.** Vinicius Domingos acompanhou a execução e relatou que viu o indicador de item adicionado e, ao abrir o carrinho, viu a tela de login. O impacto potencial é a interrupção da compra antes do checkout.

**Evidência e limites.** O histórico registra ações deliberadas de `Reset App State` e `Logout` entre casos. Os registros disponíveis não permitem reconstituir a sequência exata do episódio nem atribuir o retorno ao login a essas ações ou a uma falha da aplicação.

**Reteste interrompido.** A tentativa de verificação terminou antes do clique no carrinho. Não foi possível confirmar nem descartar o ocorrido. Os resultados conformes abaixo se referem apenas às execuções finais dos cinco casos.

## Como a sessão foi conduzida

- **Ambiente** — [SauceDemo público](https://www.saucedemo.com/), Windows, Brave em janela privativa. Fuso de referência de São Paulo (UTC−3). Versão da instância em execução não confirmada.
- **Método** — Execução assistida por agente na interface do navegador, com cliques, teclado e leitura dos controles e textos pela árvore de acessibilidade. Sem execução da suíte Playwright ou dos arquivos Gherkin pelo runner.
- **Preparação** — Conta de demonstração `standard_user`, novo login e carrinho vazio conferido em cada caso. Para separar os casos, foi usada uma nova janela privativa ou a sequência `Reset App State`, `Logout` e novo login. Dados fictícios: `Cliente`, `Teste` e `12345-678`.
- **Referências** — [Exemplos em Gherkin](bdd/checkout.feature), [casos](casos-de-teste.md), [riscos](matriz-de-riscos.md) e [suíte E2E na revisão consultada](https://github.com/viniciussundays/playwright-saucedemo-tests/blob/24aadff8ecbc62fe69c871277aa5e9fa6fe3e691/tests/e2e/saucedemo.spec.ts).

## Campos obrigatórios e recuperação · R07 e R09

**Esperado** — Com uma mochila no carrinho, deixar apenas um campo vazio e acionar `Continue`. O formulário deve impedir o avanço e identificar a omissão. Como hipótese de UX, verificar se os outros dois valores permanecem disponíveis. Completar apenas o campo omitido e conferir o produto no resumo.

| Caso e omissão | Mensagem observada no formulário | Valores preservados | Correção isolada | Resultado |
|---|---|---|---|---|
| TC09 · nome | `Error: First Name is required` | Teste e 12345-678 | Cliente | Conforme |
| TC10 · sobrenome | `Error: Last Name is required` | Cliente e 12345-678 | Teste | Conforme |
| TC11 · CEP | `Error: Postal Code is required` | Cliente e Teste | 12345-678 | Conforme |

Nos três casos, a tela permaneceu em `Checkout: Your Information`. Após a correção e novo `Continue`, o resumo exibiu uma unidade de **Sauce Labs Backpack** a US$ 29,99, mesmo preço do inventário. A retenção foi observada nas três tentativas válidas. Continua sendo uma hipótese de UX até confirmação como requisito.

Uma tentativa preliminar do TC10 foi descartada porque a coleta inseriu o CEP junto ao nome. O caso foi reiniciado e os valores foram conferidos antes do envio. A tabela registra a repetição válida.

## Revisão de dois itens · TC14 · R06 e R09

**Esperado** — Exibir apenas os dois produtos selecionados, uma unidade de cada, com os preços do inventário. O subtotal deve corresponder aos itens e o total deve incluir o imposto exibido.

| Produto | Inventário | Carrinho | Resumo |
|---|---:|---:|---:|
| Sauce Labs Backpack | US$ 29,99 | 1 × US$ 29,99 | 1 × US$ 29,99 |
| Sauce Labs Bike Light | US$ 9,99 | 1 × US$ 9,99 | 1 × US$ 9,99 |

**Observado · conforme.** O resumo mostrou só essas duas linhas e o botão `Finish` disponível. A execução parou antes da confirmação.

| Conferência em centavos | Esperado | Exibido |
|---|---:|---:|
| Subtotal | 2.999 + 999 = 3.998 | US$ 39,98 |
| Total com o imposto exibido de US$ 3,20 | 3.998 + 320 = 4.318 | US$ 43,18 |

A conta verifica a composição do total. A alíquota e a regra de arredondamento do imposto exigiriam uma referência fiscal independente.

## Controle positivo · TC07 · R06

**Esperado** — Concluir uma compra válida e receber confirmação. **Observado · conforme.** Em fluxo separado com uma mochila e os três campos preenchidos desde o início, o resumo indicou US$ 32,39. Após `Finish`, apareceram `Checkout: Complete!` e `Thank you for your order!`.

## Qual cenário automatizar primeiro?

**TC14 — revisão de dois produtos antes de confirmar.** Uma troca de item ou um total incorreto pode levar o comprador a confirmar uma compra diferente da escolhida. O TC07 existente verifica a mensagem final e poderia passar mesmo com essa divergência. Os cenários de omissão também cobrem uma lacuna, mas nesta sessão o comprador conseguiu corrigir cada erro sem redigitar dados. A retenção ainda depende de uma decisão de produto.

O teste proposto deve capturar os dois preços no inventário, identificar as linhas pelo nome, conferir o conjunto exato de produtos, a quantidade e o preço de cada um. Em centavos inteiros, deve comparar a soma das linhas com `Item total` e somar `Tax` ao subtotal calculado para conferir `Total`. Deve verificar a disponibilidade de `Finish` e parar ali. Essas comparações independem da ordem das linhas, de preços fixos e do texto das mensagens de erro.

**Limites** — Após a sessão, o [TC14 automatizado](../tests/e2e/saucedemo.spec.ts#L116) passou a conferir carrinho, resumo e disponibilidade de `Finish` sem confirmar a compra. O relato de retorno ao login permanece inconclusivo. A sessão cobriu apenas o checkout neste navegador. Os três exemplos específicos de carrinho, testes de autenticação e os demais percursos do [roteiro exploratório](relatorio-teste-exploratorio.md) ficaram fora do escopo.
