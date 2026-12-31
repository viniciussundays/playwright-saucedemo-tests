import { test, expect } from '@playwright/test';
import { LoginPage } from '../../pages/LoginPage';
import { InventoryPage } from '../../pages/InventoryPage';
import { CartPage } from '../../pages/CartPage';

// Dados de teste
const validUser = {
  username: 'standard_user',
  password: 'secret_sauce'
};

const lockedUser = {
  username: 'locked_out_user',
  password: 'secret_sauce'
};

test.describe('SauceDemo - Testes de Automação', () => {
  let loginPage: LoginPage;
  let inventoryPage: InventoryPage;
  let cartPage: CartPage;

  test.beforeEach(async ({ page }) => {
    loginPage = new LoginPage(page);
    inventoryPage = new InventoryPage(page);
    cartPage = new CartPage(page);
    
    await loginPage.goto();
  });

  test('TC01 - Login com sucesso', async ({ page }) => {
    await loginPage.login(validUser.username, validUser.password);
    
    // Verifica se foi redirecionado para o inventário
    await expect(page).toHaveURL(/.*inventory.html/);
    await expect(inventoryPage.productTitle).toHaveText('Products');
  });

  test('TC02 - Login com usuário bloqueado', async () => {
    await loginPage.login(lockedUser.username, lockedUser.password);
    
    // Verifica mensagem de erro
    expect(await loginPage.isErrorMessageVisible()).toBeTruthy();
    expect(await loginPage.getErrorMessage()).toContain('locked out');
  });

  test('TC03 - Login com credenciais inválidas', async () => {
    await loginPage.login('usuario_invalido', 'senha_errada');
    
    expect(await loginPage.getErrorMessage()).toContain('Username and password do not match');
  });

  test('TC04 - Adicionar produto ao carrinho', async ({ page }) => {
    await loginPage.login(validUser.username, validUser.password);
    
    // Adiciona um produto
    await inventoryPage.addProductToCart('Sauce Labs Backpack');
    
    // Verifica contador do carrinho
    expect(await inventoryPage.getCartItemCount()).toBe(1);
  });

  test('TC05 - Adicionar múltiplos produtos ao carrinho', async ({ page }) => {
    await loginPage.login(validUser.username, validUser.password);
    
    const produtos = ['Sauce Labs Backpack', 'Sauce Labs Bike Light'];
    await inventoryPage.addMultipleProducts(produtos);
    
    expect(await inventoryPage.getCartItemCount()).toBe(2);
  });

  test('TC06 - Remover produto do carrinho', async ({ page }) => {
    await loginPage.login(validUser.username, validUser.password);
    
    // Adiciona e depois remove
    await inventoryPage.addProductToCart('Sauce Labs Backpack');
    expect(await inventoryPage.getCartItemCount()).toBe(1);
    
    await inventoryPage.removeProductFromCart('Sauce Labs Backpack');
    expect(await inventoryPage.getCartItemCount()).toBe(0);
  });

  test('TC07 - Finalizar compra com sucesso', async ({ page }) => {
    await loginPage.login(validUser.username, validUser.password);
    
    // Adiciona produto
    await inventoryPage.addProductToCart('Sauce Labs Backpack');
    
    // Vai para o carrinho
    await inventoryPage.goToCart();
    
    // Checkout
    await cartPage.proceedToCheckout();
    await cartPage.fillCheckoutInfo('João', 'Silva', '12345-678');
    await cartPage.finishCheckout();
    
    // Verifica mensagem de sucesso
    const successMessage = await cartPage.getSuccessMessage();
    expect(successMessage).toContain('Thank you for your order!');
  });

  test('TC08 - Ordenar produtos por preço', async ({ page }) => {
    await loginPage.login(validUser.username, validUser.password);
    
    // Seleciona ordenação por preço (menor para maior)
    await page.locator('[data-test="product-sort-container"]').selectOption('lohi');
    
    // Verifica se os preços estão em ordem crescente
    const prices = await page.locator('.inventory_item_price').allTextContents();
    const numericPrices = prices.map(p => parseFloat(p.replace('$', '')));
    
    for (let i = 0; i < numericPrices.length - 1; i++) {
      expect(numericPrices[i]).toBeLessThanOrEqual(numericPrices[i + 1]);
    }
  });

  // TC09–TC11: cada campo é validado separadamente, em um contexto novo.
  const checkoutObrigatorios = [
    { id: 'TC09', campo: 'firstName', erro: 'Error: First Name is required' },
    { id: 'TC10', campo: 'lastName', erro: 'Error: Last Name is required' },
    { id: 'TC11', campo: 'postalCode', erro: 'Error: Postal Code is required' },
  ] as const;

  for (const { id, campo, erro } of checkoutObrigatorios) {
    test(`${id} - Bloquear checkout sem ${campo} e permitir correção`, async ({ page }) => {
      const produto = 'Sauce Labs Backpack';
      const dados = { firstName: 'Cliente', lastName: 'Teste', postalCode: '12345-678' };
      await loginPage.login(validUser.username, validUser.password);
      await expect(page).toHaveURL(/\/inventory\.html$/);
      const itemInventario = page.locator('.inventory_item').filter({
        has: page.getByText(produto, { exact: true }),
      });
      await expect(itemInventario).toHaveCount(1);
      const preco = await itemInventario.locator('.inventory_item_price').innerText();
      await inventoryPage.addProductToCart(produto);
      await inventoryPage.goToCart();
      await expect(page).toHaveURL(/\/cart\.html$/);
      await cartPage.proceedToCheckout();
      await expect(page).toHaveURL(/\/checkout-step-one\.html$/);
      const formulario = { ...dados, [campo]: '' };
      await cartPage.fillCheckoutInfo(formulario.firstName, formulario.lastName, formulario.postalCode);

      await expect(page).toHaveURL(/\/checkout-step-one\.html$/);
      await expect(page.locator('[data-test="error"]')).toHaveText(erro);
      await expect(page.locator('[data-test="finish"]')).not.toBeVisible();

      // Hipótese de UX observada na sessão manual: preservar os outros campos.
      for (const chave of ['firstName', 'lastName', 'postalCode'] as const) {
        await expect(page.locator(`[data-test="${chave}"]`)).toHaveValue(formulario[chave]);
      }

      // Corrige exclusivamente o campo em falta; não preenche novamente os demais.
      await page.locator(`[data-test="${campo}"]`).fill(dados[campo]);
      await page.locator('[data-test="continue"]').click();
      await expect(page).toHaveURL(/\/checkout-step-two\.html$/);
      await expect(cartPage.cartItems).toHaveCount(1);
      await expect(cartPage.cartItems.locator('.inventory_item_name')).toHaveText(produto);
      await expect(cartPage.cartItems.locator('.cart_quantity')).toHaveText('1');
      await expect(cartPage.cartItems.locator('.inventory_item_price')).toHaveText(preco);
      await expect(page.locator('[data-test="finish"]')).toBeEnabled();
    });
  }

  test('TC14 - Revisar produtos e total antes de finalizar', async ({ page }) => {
    function centavos(texto: string, campo: string, prefixo = ''): number {
      const valor = texto.trim();
      expect(valor.startsWith(prefixo), campo + ': rótulo inesperado em ' + valor).toBe(true);
      const moeda = valor.slice(prefixo.length);
      expect(moeda, campo + ': valor monetário inválido').toMatch(/^\$(0|[1-9]\d*)\.\d{2}$/);
      const inteiro = Number(moeda.slice(1).replace('.', ''));
      expect(Number.isSafeInteger(inteiro), campo + ': valor fora da faixa segura').toBe(true);
      return inteiro;
    }

    await loginPage.login(validUser.username, validUser.password);
    await expect(page, 'Login não chegou ao inventário').toHaveURL(/\/inventory\.html$/);
    const nomes = ['Sauce Labs Backpack', 'Sauce Labs Bike Light'];
    const produtos = await Promise.all(nomes.map(async nome => {
      const linha = page.locator('.inventory_item').filter({
        has: page.getByText(nome, { exact: true })
      });
      await expect(linha, nome + ' no inventário').toHaveCount(1);
      const preco = centavos(await linha.locator('.inventory_item_price').innerText(), nome);
      return { nome, quantidade: 1, preco };
    }));

    await inventoryPage.addMultipleProducts(nomes);
    await expect(inventoryPage.cartBadge).toHaveText('2');
    await inventoryPage.goToCart();
    await expect(loginPage.loginButton,
      'O login reapareceu ao abrir o carrinho').not.toBeVisible();
    await expect(page, 'Navegação para o carrinho falhou').toHaveURL(/\/cart\.html$/);

    async function conferirItens(etapa: string) {
      await expect(cartPage.cartItems, etapa + ': quantidade de linhas').toHaveCount(produtos.length);
      for (const { nome, quantidade, preco } of produtos) {
        const contexto = etapa + ' · ' + nome;
        const linha = cartPage.cartItems.filter({ has: page.getByText(nome, { exact: true }) });
        await expect(linha, contexto + ': item ausente ou duplicado').toHaveCount(1);
        await expect(linha.locator('.inventory_item_name')).toHaveText(nome);
        await expect(linha.locator('.cart_quantity'), contexto + ': quantidade').toHaveText(String(quantidade));
        const valor = await linha.locator('.inventory_item_price').innerText();
        expect(centavos(valor, contexto), contexto + ': preço unitário em centavos').toBe(preco);
      }
    }

    await conferirItens('Carrinho');
    await cartPage.proceedToCheckout();
    await expect(page, 'Formulário de checkout não abriu').toHaveURL(/\/checkout-step-one\.html$/);
    await cartPage.fillCheckoutInfo('Cliente', 'Teste', '12345-678');
    await expect(page, 'Resumo do checkout não abriu').toHaveURL(/\/checkout-step-two\.html$/);
    await conferirItens('Resumo');

    const esperado = produtos.reduce((soma, item) => soma + item.quantidade * item.preco, 0);
    const subtotal = centavos(await page.locator('.summary_subtotal_label').innerText(), 'Subtotal', 'Item total: ');
    const imposto = centavos(await page.locator('.summary_tax_label').innerText(), 'Imposto', 'Tax: ');
    const total = centavos(await page.locator('.summary_total_label').innerText(), 'Total', 'Total: ');
    expect(subtotal, 'Subtotal diferente da soma dos itens em centavos').toBe(esperado);
    expect(total, 'Total diferente da soma dos itens com o imposto exibido').toBe(esperado + imposto);

    const finalizar = page.locator('[data-test="finish"]');
    await expect(finalizar).toBeVisible();
    await expect(finalizar).toBeEnabled();
  });
});
