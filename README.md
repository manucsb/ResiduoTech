# ♻️ ResíduoTech — Sistema de Identificação e Classificação de Resíduos

MVP desenvolvido individualmente por **Manuela Giovanna dos Santos Silva** para cadastro, identificação, classificação, orientação de segregação e indicação de possibilidades de reciclagem de resíduos sólidos.

## Funcionalidades Implementadas
- **Cadastro de resíduos sólidos:** Registro persistente em SQLite com marcação explícita de dados fictícios de teste.
- **Identificação e classificação automática:** Classificação por palavras-chave ou seleção direta com associação ao padrão de cores CONAMA.
- **Orientações de segregação:** Regras práticas de higienização, desmontagem e segurança antes do descarte.
- **Indicação de possibilidades de reciclagem:** Avaliação dinâmica de viabilidade conforme o estado de conservação/contaminação do material.

## Como Executar Localmente
```bash
pip install -r requirements.txt
streamlit run app.py
