"""Cliente de LLM do agente.

gerar(prompt) recebe o prompt pronto e devolve o texto do modelo, que deve ser um JSON
no formato ChatResponse (o formato é pedido na seção # FORMATO de prompts/agente_v1.md).

Provedores (LLM_PROVIDER no .env):
  - mock: já funciona, sem chave. Devolve um JSON válido para testar o fluxo de ponta a ponta.
  - openai | anthropic | gemini: substitua pelo llm_client.py da Aula 01.
"""

import json
import os
import re

import config

# Lê as tags <doc ...> que como_xml() coloca no prompt, para o mock citar uma fonte de verdade.
# O score pode ser negativo: com KB_BACKEND=hibrido (Aula 04) ele é o logit do reranker.
_DOC = re.compile(r'<doc id="(?P<doc>[^"]+)" secao="(?P<secao>[^"]+)" score="(?P<score>-?[\d.]+)"[^>]*>')


def _gerar_mock(prompt: str) -> str:
    docs = _DOC.findall(prompt)
    if docs:
        doc, secao, score = docs[0]
        resposta = {
            "answer": f"[mock] Resposta simulada com base em {doc}, seção {secao}.",
            "sources": [{"doc": doc, "secao": secao, "score": float(score)}],
            "needs_human": False,
            "intent": "politica",
        }
    else:
        resposta = {
            "answer": "[mock] Resposta simulada. Configure LLM_PROVIDER no .env para usar um modelo real.",
            "sources": [],
            "needs_human": False,
            "intent": "outros",
        }
    return json.dumps(resposta, ensure_ascii=False)


_CERCAS = re.compile(r"^```(?:json)?\s*|\s*```$", re.IGNORECASE)

TIMEOUT_S = 60.0

# Temperatura padrão do agente. O juiz (Aula 04) chama gerar(prompt, temperatura=0.0).
TEMPERATURA = 0.1


def _sem_cercas(texto: str) -> str:
    """Remove ```json ... ``` e qualquer texto em volta do objeto JSON, se o modelo tiver colocado."""
    texto = _CERCAS.sub("", texto.strip()).strip()
    inicio, fim = texto.find("{"), texto.rfind("}")
    return texto[inicio : fim + 1] if 0 <= inicio < fim else texto


def _gerar_openai(prompt: str, temperatura: float = TEMPERATURA) -> str:
    """OpenAI (ou gateway compatível, com LLM_BASE_URL no .env). Chave e modelo vêm do .env."""
    from openai import BadRequestError, OpenAI

    cliente = OpenAI(
        api_key=config.LLM_API_KEY,
        base_url=os.getenv("LLM_BASE_URL", "").strip() or None,
        timeout=TIMEOUT_S,
    )
    pedido = {
        "model": config.LLM_MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"},
    }
    try:
        resp = cliente.chat.completions.create(temperature=temperatura, **pedido)
    except BadRequestError:
        # Alguns modelos não aceitam temperature diferente do padrão.
        resp = cliente.chat.completions.create(**pedido)
    return _sem_cercas(resp.choices[0].message.content or "")


def _gerar_anthropic(prompt: str, temperatura: float = TEMPERATURA) -> str:
    """Anthropic (Claude). Chave e modelo vêm do .env."""
    from anthropic import Anthropic, BadRequestError

    cliente = Anthropic(api_key=config.LLM_API_KEY, timeout=TIMEOUT_S)
    pedido = {
        "model": config.LLM_MODEL,
        "max_tokens": 1024,
        "messages": [{"role": "user", "content": prompt}],
    }
    try:
        resp = cliente.messages.create(temperature=temperatura, **pedido)
    except BadRequestError:
        # Alguns modelos não aceitam temperature diferente do padrão.
        resp = cliente.messages.create(**pedido)
    texto = "".join(bloco.text for bloco in resp.content if bloco.type == "text")
    return _sem_cercas(texto)


def _gerar_gemini(prompt: str) -> str:
    raise NotImplementedError("Lab 2 · Parte 2: substitua pelo llm_client.py da Aula 01 (gemini)")


_PROVEDORES = {
    "mock": _gerar_mock,
    "openai": _gerar_openai,
    "anthropic": _gerar_anthropic,
    "gemini": _gerar_gemini,
}


def gerar(prompt: str, temperatura: float | None = None) -> str:
    """Envia o prompt ao provedor configurado e devolve o texto da resposta.

    temperatura: None usa a padrão do agente (TEMPERATURA). O juiz passa 0.0, para a mesma resposta
    receber a mesma nota em toda execução. O provedor mock ignora o parâmetro.
    """
    funcao = _PROVEDORES[config.LLM_PROVIDER]
    if temperatura is None or config.LLM_PROVIDER in ("mock", "gemini"):
        return funcao(prompt)
    return funcao(prompt, temperatura)
