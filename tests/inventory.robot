*** Settings ***
Documentation    Testes funcionais de API REST: estoque, idempotência e concorrência.
Library          libraries.InventoryKeywords.InventoryKeywords
Test Setup       Start Mock API
Test Teardown    Stop Mock API

*** Test Cases ***
CT001 - Reserva Bem Sucedida
    ${res}=    Reserve    ${3}
    Status Should Be    ${res}    201
    Stock Should Be    7

CT002 - Estoque Insuficiente
    ${res}=    Reserve    ${11}
    Status Should Be    ${res}    409
    Error Should Be    ${res}    INSUFFICIENT_STOCK
    Stock Should Be    10

CT003 - Idempotencia Com Mesma Chave
    ${first}=     Reserve    ${3}    key=chave-123
    ${second}=    Reserve    ${3}    key=chave-123
    Status Should Be    ${first}    201
    Status Should Be    ${second}    200
    Same Reservation Should Be Returned    ${first}    ${second}
    Stock Should Be    7

CT004 - Chave Reutilizada Com Payload Diferente
    ${first}=     Reserve    ${3}    key=chave-123
    ${second}=    Reserve    ${4}    key=chave-123
    Status Should Be    ${first}    201
    Status Should Be    ${second}    409
    Error Should Be    ${second}    IDEMPOTENCY_CONFLICT
    Stock Should Be    7

CT005 - Quantidade Zero
    ${res}=    Reserve    ${0}
    Status Should Be    ${res}    422
    Error Should Be    ${res}    INVALID_QUANTITY

CT006 - Quantidade Negativa
    ${res}=    Reserve    ${-1}
    Status Should Be    ${res}    422

CT007 - Quantidade Booleana
    ${res}=    Reserve    ${True}
    Status Should Be    ${res}    422

CT008 - Quantidade String
    ${res}=    Reserve    dois
    Status Should Be    ${res}    422

CT009 - SKU Inexistente
    ${res}=    Reserve    ${1}    sku=SKU-999
    Status Should Be    ${res}    404
    Error Should Be    ${res}    SKU_NOT_FOUND

CT010 - JSON Malformado
    ${res}=    Reserve Raw    {broken
    Status Should Be    ${res}    400
    Error Should Be    ${res}    INVALID_JSON

CT011 - Concorrencia Sem Overselling
    Concurrent Reservations Should Preserve Stock

CT012 - Reservas Distintas Possuem IDs Diferentes
    ${first}=    Reserve    ${2}
    ${second}=    Reserve    ${2}
    Different IDs Should Be Returned    ${first}    ${second}
    Stock Should Be    6

CT013 - Content Type Invalido
    ${res}=    Reserve Raw    hello    text/plain
    Status Should Be    ${res}    415
