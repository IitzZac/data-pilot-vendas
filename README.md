# Data Pilot

Painel de vendas em Streamlit + Plotly com chat conectado ao OpenRouter via *tool calling*. Todo cálculo fica no Python; o modelo apenas seleciona a ferramenta e explica o resultado.

## Origem dos dados
Base de vendas em `data/sales.csv` (com limpeza em `src/data_prep.py` e salvamento/leitura em `data/sales_clean.csv` com `;` como separador e `,` como decimal).

## Como instalar, configurar o `.env` e rodar
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env       # preencha OPENROUTER_API_KEY e OPENROUTER_MODEL=openrouter/free
python scripts/make_sample_sales.py
streamlit run app.py
