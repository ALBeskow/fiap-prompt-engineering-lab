"""Diagnóstico do v3 no golden: em que etapa cada pergunta se perde? (Grupo 07, apoio ao placar)

Para cada pergunta do golden_v3.json, mostra a nota do reranker no melhor trecho, a posição da
evidência depois do reranker e se o trecho passa do KB_LIMIAR. Serve para preencher, no placar,
a coluna "camada que falhou": busca, reranker ou limiar.

Uso (com o uvicorn parado):  python diagnostico_v3.py
"""

import json

import config
import kb_hibrido
import metricas
import reranker

SAIDA = metricas.BASE_DIR / "results" / "diagnostico_v3.json"

linhas = []
print(f"KB_LIMIAR={config.KB_LIMIAR} · KB_TOP_K={config.KB_TOP_K} · candidatos {config.KB_CANDIDATOS}\n")
print(f"{'id':<5}{'armadilha':<19}{'top-1':>7}  {'evidência':<26}{'nota dela':>9}  passa?  pergunta")
for p in metricas.carregar_golden(avisar=False):
    candidatos = kb_hibrido.buscar(p["pergunta"], k=config.KB_CANDIDATOS)
    pos_hibrida = metricas.posicao(candidatos, p)
    ordenados = reranker.reordenar(p["pergunta"], candidatos)
    pos = metricas.posicao(ordenados, p)
    top1 = ordenados[0]["score"] if ordenados else None
    nota_evid = ordenados[pos - 1]["score"] if pos else None
    acima = sum(c["score"] >= config.KB_LIMIAR for c in ordenados[: config.KB_TOP_K])
    if not p["tem_resposta"]:
        onde = "sem resposta na base"
    elif pos is None:
        onde = "fora dos candidatos"
    else:
        onde = f"posição {pos} (híbrida: {pos_hibrida})"
    passa = "sim" if acima else "NÃO"
    linhas.append({"id": p["id"], "armadilha": p["armadilha"], "tem_resposta": p["tem_resposta"],
                   "top1_rerank": top1, "posicao_rerank": pos, "posicao_hibrida": pos_hibrida,
                   "nota_evidencia": nota_evid, "trechos_acima_do_limiar": acima, "pergunta": p["pergunta"]})
    print(f"{p['id']:<5}{p['armadilha']:<19}{top1:>7.2f}  {onde:<26}"
          f"{(f'{nota_evid:.2f}' if nota_evid is not None else '—'):>9}  {passa:<6}  {p['pergunta'][:55]}")

SAIDA.write_text(json.dumps({"kb_limiar": config.KB_LIMIAR, "kb_top_k": config.KB_TOP_K, "linhas": linhas},
                            ensure_ascii=False, indent=1), encoding="utf-8")
print(f"\nGravado em {SAIDA}")
