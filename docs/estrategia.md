# Estratégia de QA — Inventory API

## Objetivo
Garantir que uma reserva de estoque preserve a consistência mesmo diante de concorrência e reprocessamento.

## Cobertura
- REST para consultar e reservar estoque.
- Classes de equivalência, valores-limite, tipos inválidos e SKU inexistente.
- Idempotência: mesma chave e mesmo payload não reduzem estoque novamente.
- Colisão: mesma chave com payload diferente é rejeitada.
- Concorrência: duas reservas simultâneas de sete itens não podem ser aprovadas quando o saldo é dez.

## Critérios de aceite
- HTTP 201 para nova reserva.
- HTTP 200 no reprocessamento idempotente.
- HTTP 409 em estoque insuficiente.
- Saldo nunca pode ser negativo.

## Isolamento
Servidor HTTP efêmero por caso, com estado em memória e teardown.
