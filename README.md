# QA Robot Inventory — Automação REST com Robot Framework

Projeto de portfólio de QA em Python e Robot Framework, com API local de estoque e validação de consistência transacional.

## Executar

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m robot --pythonpath . --outputdir reports/robot tests/inventory.robot
python -m pytest -v
```

## Cobertura

Reservas positivas e negativas, validação de tipos, estoque insuficiente, idempotência, colisões de chave, concorrência e prevenção de overselling.

## CI

GitHub Actions executa Robot Framework e Pytest em push e pull requests.

Documentação complementar em `docs/estrategia.md`. Não inclua segredos; use `.env.example`.
