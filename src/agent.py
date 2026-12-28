import json
import os
import pandas as pd
import requests
from dotenv import load_dotenv
from src.metrics import receita_mensal, resumo_vendas

load_dotenv()

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "resumo_vendas",
            "description": (
                "Retorna receita total, pedidos concluídos, ticket médio, clientes únicos, "
                "receita média por cliente e taxa de cancelamento. Use para perguntas de resumo "
                "ou métricas gerais de vendas."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {"type": "string", "description": "Categoria opcional para filtrar."},
                    "data_inicio": {"type": "string", "description": "Data inicial YYYY-MM-DD opcional."},
                    "data_fim": {"type": "string", "description": "Data final YYYY-MM-DD opcional."},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "receita_mensal_tool",
            "description": "Retorna a série mensal de receita de pedidos concluídos para responder evolução por mês.",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {"type": "string", "description": "Categoria opcional para filtrar."},
                    "data_inicio": {"type": "string", "description": "Data inicial YYYY-MM-DD opcional."},
                    "data_fim": {"type": "string", "description": "Data final YYYY-MM-DD opcional."},
                },
            },
        },
    },
]


def _run_tool(df: pd.DataFrame, name: str, args: dict) -> str:
    allowlist = {
        "resumo_vendas": lambda a: resumo_vendas(
            df, a.get("categoria"), a.get("data_inicio"), a.get("data_fim")
        ),
        "receita_mensal_tool": lambda a: receita_mensal(
            df, a.get("categoria"), a.get("data_inicio"), a.get("data_fim")
        ).to_dict(orient="records"),
    }
    if name not in allowlist:
        return json.dumps({"erro": f"Ferramenta não permitida: {name}"}, ensure_ascii=False)
    return json.dumps(allowlist[name](args or {}), ensure_ascii=False)


def ask_data_pilot(df: pd.DataFrame, prompt: str) -> tuple[str, list[dict]]:
    api_key = os.getenv("OPENROUTER_API_KEY")
    model = os.getenv("OPENROUTER_MODEL", "openrouter/free")
    if not api_key:
        return "Configure OPENROUTER_API_KEY no arquivo .env para usar o chat.", []

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    messages = [
        {
            "role": "system",
            "content": (
                "Você é o assistente do Data Pilot. Nunca invente números; "
                "sempre chame as ferramentas disponíveis e responda em português."
            ),
        },
        {"role": "user", "content": prompt},
    ]

    traces = []
    payload = {"model": model, "messages": messages, "tools": TOOLS, "tool_choice": "auto"}
    resp = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=45)
    resp.raise_for_status()
    msg = resp.json()["choices"][0]["message"]

    tool_calls = msg.get("tool_calls") or []
    if tool_calls:
        messages.append(msg)
        for call in tool_calls:
            fn_name = call["function"]["name"]
            raw_args = call["function"].get("arguments") or "{}"
            args = json.loads(raw_args) if isinstance(raw_args, str) else raw_args
            result = _run_tool(df, fn_name, args)
            traces.append({"tool": fn_name, "args": args, "result": result})
            messages.append({"role": "tool", "tool_call_id": call["id"], "content": result})

        resp2 = requests.post(
            OPENROUTER_URL,
            headers=headers,
            json={"model": model, "messages": messages},
            timeout=45,
        )
        resp2.raise_for_status()
        final_text = resp2.json()["choices"][0]["message"].get("content") or "Sem resposta textual."
        return final_text, traces

    return msg.get("content") or "O modelo não acionou ferramenta para essa pergunta.", traces