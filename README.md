# Playwright SauceDemo — portfólio de QA

[![Playwright Tests](https://github.com/viniciussundays/playwright-saucedemo-tests/actions/workflows/playwright.yml/badge.svg?branch=main)](https://github.com/viniciussundays/playwright-saucedemo-tests/actions/workflows/playwright.yml)

Projeto independente de testes com **Playwright e TypeScript**, voltado à qualidade do fluxo de compra do SauceDemo. Apresenta automação e documentação de decisões de QA: riscos, escopo, cenários e limitações.

## O que este projeto demonstra

- Planejamento de cenários positivos e negativos para fluxos de negócio.
- Nove testes E2E no navegador, organizados com Page Object Model.
- Quatro testes de API em JSONPlaceholder usando o contexto `request` do Playwright.
- Execução automatizada em pushes e pull requests pelo GitHub Actions.
- Relatório HTML e configuração de evidências de falha.

**Escopos separados:** os testes de API usam JSONPlaceholder, não uma API interna do SauceDemo. As operações de escrita nesse serviço são simuladas e não comprovam persistência de dados.

## Evidências de QA

- [Automação Playwright · testes E2E implementados](tests/e2e/saucedemo.spec.ts)
- [Sessão de checkout · resultados dos cinco exemplos e recomendação de regressão](docs/sessao-checkout.md)
- [BDD em Gherkin · carrinho, checkout e rastreabilidade dos cenários manuais](docs/bdd/README.md)
- [Postman e Newman · API local independente de pedidos com persistência em SQLite](docs/api-pedidos/README.md)
- [SQL para QA · exercício independente de conciliação de pedidos em PostgreSQL](docs/sql/README.md)

## Cobertura atual

| Área | Cenários automatizados |
| --- | --- |
| Login | Acesso válido, usuário bloqueado e credenciais inválidas |
| Carrinho | Inclusão de um produto, inclusão de vários produtos e remoção do último item |
| Checkout | Confirmação da compra (TC07) e revisão de itens e totais antes de finalizar (TC14) |
| Inventário | Ordenação por preço crescente |
| API independente | GET de posts, POST, PUT e DELETE no JSONPlaceholder |

A suíte está configurada para Chromium. A tabela descreve a cobertura implementada, e não cobertura completa do produto nem garantia de aprovação em toda execução.

## Instalação e execução

Pré-requisitos: Node.js 20 ou superior e npm.

```bash
npm ci
npx playwright install chromium
npm test
```

```bash
npm run test:e2e -- --grep TC14  # somente revisão do checkout
npm run test:e2e   # somente E2E do SauceDemo
npm run test:api   # somente API do JSONPlaceholder
npm run test:list # lista os testes sem executá-los
npm run report    # abre o relatório HTML após a execução
```

`BASE_URL` pode sobrescrever o endereço do SauceDemo. O padrão é `https://www.saucedemo.com`. Os testes de API usam seus próprios endereços no JSONPlaceholder.

## Resultados e evidências

[Consultar execuções e resultados no GitHub Actions](https://github.com/viniciussundays/playwright-saucedemo-tests/actions/workflows/playwright.yml).

Ao abrir uma execução, consulte o resultado do job `test` e o artefato `playwright-report`, enquanto disponível. Baixe e extraia o artefato para consultar o relatório HTML. Localmente, execute `npm run report`.

A configuração registra screenshots em falhas, trace na primeira repetição e vídeo de falhas no CI. O workflow publica a pasta do relatório HTML por 30 dias. A disponibilidade de cada evidência depende do resultado e da execução correspondente.

## Documentação de qualidade

- [Estratégia de testes](docs/estrategia-de-testes.md)
- [Matriz de riscos](docs/matriz-de-riscos.md)
- [Casos de teste e evolução planejada](docs/casos-de-teste.md)
- [Roteiro de teste exploratório](docs/relatorio-teste-exploratorio.md)
- [Exemplo de relatório de bug](docs/exemplo-relatorio-bug.md)
- [Limitações conhecidas](docs/limitacoes-conhecidas.md)

A sessão assistida cobriu o checkout. O roteiro exploratório completo ainda aguarda execução manual. O exemplo de bug é ilustrativo e não representa defeito confirmado. Os documentos distinguem cenários automatizados de cobertura planejada.

## Estrutura

```text
.github/workflows/    execução no GitHub Actions
docs/                estratégia, riscos, cenários e limitações
pages/               Page Objects
test-data/           dados de apoio
tests/e2e/           cenários do SauceDemo
tests/API/           exemplos independentes de API
utils/               utilitários de apoio
playwright.config.ts configuração de execução e relatórios
```

## Autor

[Vinicius Domingos](https://www.linkedin.com/in/vinicius-domingos-b42051155/) — Analista de QA com experiência anterior em suporte técnico e estudante de ADS no IFRS. Este repositório é um projeto de aprofundamento independente.
