"""Lista os modelos que a chave do grupo enxerga no gateway e testa cada um com uma chamada mínima.

Uso:  python listar_modelos.py
Lê LLM_API_KEY e LLM_BASE_URL do .env. Não imprime nem grava a chave.
"""

import os

import config
from openai import OpenAI

cliente = OpenAI(api_key=config.LLM_API_KEY, base_url=os.getenv("LLM_BASE_URL", "").strip() or None, timeout=40.0)

try:
    modelos = sorted(m.id for m in cliente.models.list().data)
except Exception as erro:
    print(f"Não consegui listar os modelos ({type(erro).__name__}): {str(erro)[:200]}")
    modelos = []

if not modelos:
    print("O gateway não devolveu a lista. Peça ao professor os nomes dos modelos disponíveis.")
for nome in modelos:
    if any(p in nome.lower() for p in ("embed", "whisper", "tts", "dall", "image", "rerank")):
        print(f"  --    {nome}  (não é modelo de conversa)")
        continue
    try:
        cliente.chat.completions.create(model=nome, messages=[{"role": "user", "content": "Responda: ok"}], max_tokens=5)
        print(f"  OK    {nome}")
    except Exception as erro:
        print(f"  ERRO  {nome}  ({type(erro).__name__}: {str(erro)[:90]})")

print(f"\nModelo atual no .env: {config.LLM_MODEL}")
