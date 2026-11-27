"""Orquestração do Quantum Knowledge Agent.

Fluxo completo (o que vocês vão construir):

    1. rotear    -> router.rotear(mensagem) decide: pedido, politica, ambos, recusa ou outros
    2. buscar    -> kb.buscar(pergunta) traz os trechos das políticas com score
    3. consultar -> quantum_client.consultar_pedido(numero) e consultar_envio(numero) trazem os dados reais
    4. gerar     -> monta o prompt de prompts/agente_v1.md e chama llm_client.gerar(prompt)
    5. validar   -> confere o JSON do LLM contra o ChatResponse antes de devolver ao front

No estado inicial, responder() só devolve "Backend no ar." para provar a integração com o front.
"""

from pathlib import Path

import config
from schemas import ChatRequest, ChatResponse

# Score mínimo de similaridade para aceitar um trecho como evidência (Lab 2 · Parte 1 ajuda a escolher).
LIMIAR = config.KB_LIMIAR

# Resposta fixa para tentativas de burlar as regras (intent "recusa").
RECUSA = (
    "Não posso fazer isso. Posso ajudar com dúvidas sobre pedidos, trocas, "
    "devoluções, garantia e outras políticas da Quantum Commerce."
)

# Resposta fixa quando não há evidência suficiente (needs_human = true).
CONFIRMAR = (
    "Não encontrei essa informação nas políticas da Quantum Commerce. "
    "Vou encaminhar para um atendente humano confirmar com você."
)

# Modelo do prompt. É usado com .format(documentos=..., dados_pedido=..., pergunta=...).
PROMPT_PATH = Path(__file__).resolve().parent / "prompts" / "agente_v1.md"


def como_xml(trechos: list[dict]) -> str:
    """Converte os trechos devolvidos por kb.buscar() em XML para o bloco <documentos> do prompt.

    Cada trecho vira uma linha no formato:

        <doc id="quantum_returns.md" secao="3.1" score="0.84">texto do trecho</doc>

    Score com 2 casas decimais. Lista vazia vira string vazia.
    """
    # TODO [Lab 2 · Parte 2] Gere uma tag <doc> por trecho e junte com "\n".
    # Dica: use t["doc"], t["secao"], t["score"] e t["texto"]; formate o score com f"{score:.2f}".
    raise NotImplementedError("Lab 2 · Parte 2: implemente como_xml(trechos) em agent.py")


def responder(req: ChatRequest) -> ChatResponse:
    """Recebe a mensagem do cliente e devolve a resposta no contrato ChatResponse.

    Qualquer exceção lançada aqui é capturada em main.py e vira needs_human = true.
    """
    # TODO [Lab 2 · Parte 2] Etapa 1 · ROTEAR
    # Dica: intent = router.rotear(req.message). Se for "recusa", devolva RECUSA com intent="recusa".

    # TODO [Lab 2 · Parte 2] Etapa 2 · BUSCAR
    # Dica: para "politica" ou "ambos", trechos = kb.buscar(req.message, k=3)
    # e descarte os que tiverem score < LIMIAR. Sem trechos: devolva CONFIRMAR com needs_human=True.

    # TODO [Lab 1 · Parte 3] Etapa 3 · CONSULTAR (rota de pedido)
    # Dica: para "pedido" ou "ambos", extraia o número com router.PEDIDO.search(req.message) e chame
    # quantum_client.consultar_pedido(numero) e consultar_envio(numero). Trate httpx.HTTPError e LookupError.

    # TODO [Lab 2 · Parte 2] Etapa 4 · GERAR
    # Dica: PROMPT_PATH.read_text(encoding="utf-8").format(documentos=como_xml(trechos),
    # dados_pedido=json.dumps(pedido, ensure_ascii=False), pergunta=req.message) e llm_client.gerar(prompt).

    # TODO [Lab 2 · Parte 2] Etapa 5 · VALIDAR
    # Dica: ChatResponse.model_validate_json(saida_do_llm). Confira se cada fonte citada
    # veio da busca (doc + secao) e use o score real do kb, nunca o que o LLM escreveu.

    return ChatResponse(answer="Backend no ar.", intent="desconhecida")
