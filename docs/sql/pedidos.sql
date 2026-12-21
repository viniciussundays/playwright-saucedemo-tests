-- Laboratório fictício. Executar o arquivo inteiro em uma sessão nova.
BEGIN;

CREATE TEMP TABLE qa_clientes (
    id integer PRIMARY KEY,
    nome text NOT NULL
) ON COMMIT DROP;

CREATE TEMP TABLE qa_pedidos (
    id integer PRIMARY KEY,
    cliente_id integer NOT NULL REFERENCES qa_clientes(id),
    data_pedido date NOT NULL,
    status text NOT NULL,
    total numeric(12,2) NOT NULL
) ON COMMIT DROP;

CREATE TEMP TABLE qa_itens (
    pedido_id integer REFERENCES qa_pedidos(id),
    produto text,
    quantidade integer NOT NULL CHECK (quantidade > 0),
    preco_unitario numeric(12,2) NOT NULL,
    PRIMARY KEY (pedido_id, produto)
) ON COMMIT DROP;

CREATE TEMP TABLE qa_pagamentos (
    id integer PRIMARY KEY,
    pedido_id integer NOT NULL REFERENCES qa_pedidos(id),
    situacao text NOT NULL,
    valor numeric(12,2) NOT NULL
) ON COMMIT DROP;

INSERT INTO qa_clientes VALUES (1, 'Cliente Alfa'), (2, 'Cliente Beta');

INSERT INTO qa_pedidos VALUES
    (101, 1, '2026-03-01', 'pago', 50.00),
    (102, 2, '2026-03-05', 'pendente', 12.50),
    (103, 1, '2026-03-11', 'pago', 20.00),
    (104, 2, '2026-03-15', 'pago', 40.00),
    (105, 2, '2026-03-31', 'pago', 18.00),
    (106, 1, '2026-04-01', 'pago', 10.00);

INSERT INTO qa_itens VALUES
    (101, 'Caderno', 2, 15.00),
    (101, 'Estojo', 1, 20.00),
    (102, 'Bloco', 1, 12.50),
    (104, 'Caderno', 2, 15.00),
    (105, 'Caneta', 3, 6.00),
    (106, 'Lápis', 2, 5.00);

INSERT INTO qa_pagamentos VALUES
    (1, 101, 'aprovado', 30.00),
    (2, 101, 'aprovado', 20.00),
    (3, 101, 'recusado', 50.00),
    (4, 103, 'aprovado', 20.00),
    (5, 104, 'aprovado', 40.00),
    (6, 105, 'aprovado', 15.00);

-- 1. Quais pedidos pagos foram registrados em março?
SELECT id, data_pedido, total
FROM qa_pedidos
WHERE data_pedido >= DATE '2026-03-01'
  AND data_pedido < DATE '2026-04-01'
  AND status = 'pago'
ORDER BY data_pedido, id;

-- 2. Quem fez o pedido 101 e quanto custou cada linha?
SELECT p.id, c.nome, p.data_pedido, p.status, i.produto, i.quantidade,
       i.preco_unitario, i.quantidade * i.preco_unitario AS subtotal
FROM qa_pedidos p
JOIN qa_clientes c ON c.id = p.cliente_id
JOIN qa_itens i ON i.pedido_id = p.id
WHERE p.id = 101
ORDER BY i.produto;

-- 3. Quantos pedidos há em cada status e qual o valor registrado?
SELECT status, count(*) AS pedidos, sum(total) AS valor_registrado
FROM qa_pedidos
GROUP BY status
ORDER BY status;

-- 4. Quais pedidos estão sem itens ou sem qualquer tentativa de pagamento?
SELECT p.id, i.pedido_id IS NULL AS sem_itens,
       g.pedido_id IS NULL AS sem_pagamentos
FROM qa_pedidos p
LEFT JOIN (SELECT DISTINCT pedido_id FROM qa_itens) i ON i.pedido_id = p.id
LEFT JOIN (SELECT DISTINCT pedido_id FROM qa_pagamentos) g ON g.pedido_id = p.id
WHERE i.pedido_id IS NULL OR g.pedido_id IS NULL
ORDER BY p.id;

-- 5. Onde os valores divergem? Somar cada origem antes de juntar.
WITH itens AS (
    SELECT pedido_id, sum(quantidade * preco_unitario) AS total_itens
    FROM qa_itens
    GROUP BY pedido_id
), aprovados AS (
    SELECT pedido_id, sum(valor) AS recebido
    FROM qa_pagamentos
    WHERE situacao = 'aprovado'
    GROUP BY pedido_id
)
SELECT p.id, p.total AS registrado, i.total_itens, a.recebido,
       coalesce(i.total_itens, 0) - p.total AS diferenca_itens,
       CASE WHEN p.status = 'pago' THEN coalesce(a.recebido, 0) - p.total END AS diferenca_pago
FROM qa_pedidos p
LEFT JOIN itens i ON i.pedido_id = p.id
LEFT JOIN aprovados a ON a.pedido_id = p.id
WHERE coalesce(i.total_itens, 0) <> p.total
   OR (p.status = 'pago' AND coalesce(a.recebido, 0) <> p.total)
ORDER BY p.id;

ROLLBACK;
