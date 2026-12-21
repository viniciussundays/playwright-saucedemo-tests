# language: pt
Funcionalidade: Corrigir os dados e revisar a compra antes de confirmar
  Como comprador, quero resolver um erro de preenchimento sem refazer a compra.

  Contexto:
    Dado que iniciei uma sessão independente como comprador padrão com carrinho vazio
    E adicionei "Sauce Labs Backpack" e anotei seu preço no inventário

  @R06 @TC07
  Cenário: Concluir a compra após a revisão
    Dado que abri o carrinho e avancei para o formulário de checkout
    Quando informo nome "Cliente", sobrenome "Teste" e CEP "12345-678"
    E avanço até o resumo e confirmo em "Finish"
    Então devo ver a mensagem "Thank you for your order!"

  @R07 @R09
  Esquema do Cenário: <caso> - identificar a ausência de <campo> e corrigir sem perder a compra
    Dado que abri o carrinho e avancei para o formulário de checkout
    Quando preencho nome "<nome>", sobrenome "<sobrenome>" e CEP "<cep>"
    E tento avançar em "Continue"
    Então devo permanecer no formulário com um erro que identifique o campo "<campo>"
    E os outros dois campos devem manter os valores informados
    Quando completo apenas o campo "<campo>" com "<correcao>" e tento avançar novamente
    Então devo ver o resumo com uma unidade de "Sauce Labs Backpack"
    E o preço unitário deve ser igual ao anotado no inventário

    Exemplos:
      | caso | campo     | nome    | sobrenome | cep       | correcao  |
      | TC09 | nome      |         | Teste     | 12345-678 | Cliente   |
      | TC10 | sobrenome | Cliente |           | 12345-678 | Teste     |
      | TC11 | CEP       | Cliente | Teste     |           | 12345-678 |

  @R06 @R09 @TC14
  Cenário: Conferir nomes, preços e total antes de autorizar a compra
    Dado que também adicionei "Sauce Labs Bike Light" e anotei seu preço
    E abri o carrinho e avancei para o formulário de checkout
    Quando informo nome "Cliente", sobrenome "Teste" e CEP "12345-678"
    E avanço em "Continue"
    Então o resumo deve listar somente "Sauce Labs Backpack" e "Sauce Labs Bike Light", uma unidade de cada
    E cada preço deve corresponder ao anotado para aquele produto
    E "Item total" deve ser a soma dos dois preços
    E "Total" deve ser a soma de "Item total" e "Tax" em centavos
    E devo poder revisar os valores com "Finish" disponível antes da confirmação
