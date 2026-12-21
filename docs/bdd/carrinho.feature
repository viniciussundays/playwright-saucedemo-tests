# language: pt
Funcionalidade: Manter a seleção enquanto comparo produtos
  Como comprador, quero reconhecer o que escolhi antes de pagar.

  Contexto:
    Dado que iniciei uma sessão independente como comprador padrão no inventário
    E meu carrinho está vazio

  @R05 @R09 @TC12
  Cenário: Continuar comprando sem perder o primeiro item
    Quando adiciono "Sauce Labs Backpack" e abro o carrinho
    E volto ao inventário por "Continue Shopping"
    Então o contador do carrinho deve mostrar 1
    Quando adiciono "Sauce Labs Bike Light" e reabro o carrinho
    Então o contador deve mostrar 2
    E devo ver uma unidade de "Sauce Labs Backpack" e uma de "Sauce Labs Bike Light"

  @R05 @R09 @TC13
  Cenário: Remover só o produto indesejado e conferir que ele não reaparece
    Dado que adicionei "Sauce Labs Backpack" e "Sauce Labs Bike Light"
    E abri o carrinho
    Quando removo "Sauce Labs Backpack" no carrinho
    Então devo ver apenas "Sauce Labs Bike Light" com quantidade 1
    E o contador deve mostrar 1
    Quando volto ao inventário e reabro o carrinho
    Então devo continuar vendo apenas "Sauce Labs Bike Light" com quantidade 1
    E o contador deve mostrar 1

  @R05 @TC13
  Cenário: Corrigir a remoção acidental do último produto
    Dado que adicionei "Sauce Labs Backpack" e abri o carrinho
    Quando removo "Sauce Labs Backpack" no carrinho
    Então a lista deve ficar vazia e o indicador numérico deve desaparecer
    Quando volto ao inventário e adiciono "Sauce Labs Backpack" novamente
    E abro o carrinho
    Então devo ver apenas uma unidade de "Sauce Labs Backpack"
    E o contador deve mostrar 1
