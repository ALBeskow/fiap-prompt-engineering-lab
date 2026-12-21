"""Roda a medição da entrega do agente v3 de ponta a ponta (Aula 04 · Lab 2 · Partes 3 e 4). Grupo 07.

O README pede a mesma sequência à mão: subir o backend como v2, rodar o golden, parar, subir como v3,
rodar o golden de novo, avaliar, julgar e comparar. Este script faz essa sequência sozinho, para as
duas versões serem medidas no MESMO golden, com o mesmo LLM, sem ninguém editar o .env no meio.

    python entrega_v3.py respostas   # 1) v2 e v3 respondem o golden; grava os testes e as métricas por regra
    python juiz.py calibrar          # 2) (à mão) o grupo dá as notas; rode de novo para ver a concordância
    python entrega_v3.py juiz        # 3) o juiz avalia as duas versões e a regressão decide

Pare o uvicorn antes (Ctrl+C): o script sobe e derruba o servidor dele, na porta 8000.
A chave do LLM continua só no .env: este script não lê, não imprime e não grava a chave.
"""

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

import httpx

BASE = Path(__file__).resolve().parent
RESULTADOS = BASE / "results"
URL = "http://localhost:8000"

# Como cada versão sobe. O que não está aqui vem do .env (LLM, API da Quantum, modelo de embeddings).
VERSOES = {
    # v2 da Aula 03: Qdrant com filtro de vigência, limiar na escala do cosseno.
    "v2": {"KB_BACKEND": "qdrant", "KB_LIMIAR": "0.83", "KB_TOP_K": "4"},
    # v3 da Aula 04: BM25 + Qdrant (RRF) + reranker, limiar na escala do reranker (logit).
    "v3": {"KB_BACKEND": "hibrido", "KB_LIMIAR": "-1.1", "KB_TOP_K": "3", "KB_CANDIDATOS": "20"},
}
TESTES = {"v2": RESULTADOS / "teste_v2_golden.jsonl", "v3": RESULTADOS / "teste_v3.jsonl"}
METRICAS = {"v2": RESULTADOS / "metricas_v2.json", "v3": RESULTADOS / "metricas_v3.json"}


def py(*args: str, env: dict | None = None) -> int:
    """Roda um script do backend com o mesmo Python (o do .venv) e mostra a saída na tela."""
    print(f"\n$ python {' '.join(args)}")
    return subprocess.call([sys.executable, *args], cwd=BASE, env=env)


def no_ar() -> bool:
    try:
        return httpx.get(f"{URL}/health", timeout=2.0).status_code == 200
    except httpx.HTTPError:
        return False


def conferir_llm() -> bool:
    """Uma chamada mínima ao LLM, para falhar aqui (com mensagem clara) e não no meio do teste."""
    sys.path.insert(0, str(BASE))
    import config
    import llm_client

    if config.LLM_PROVIDER == "mock":
        print("O .env está com LLM_PROVIDER=mock. Para a entrega é preciso um LLM real (veja o README, seção 6).")
        return False
    try:
        llm_client.gerar('Responda somente com este JSON: {"ok": true}')
    except Exception as erro:  # qualquer falha do provedor vira uma mensagem, sem expor a chave
        print(f"O LLM não respondeu ({type(erro).__name__}): {str(erro)[:300]}")
        print("Confira LLM_PROVIDER, LLM_MODEL, LLM_API_KEY e LLM_BASE_URL no .env (401 = chave ou endereço; 404 = modelo).")
        return False
    print(f"LLM respondendo: provedor {config.LLM_PROVIDER}, modelo {config.LLM_MODEL}.")
    return True


def com_servidor(versao: str, tarefa) -> int:
    """Sobe o backend configurado como a versão, espera ficar no ar, roda a tarefa e derruba."""
    env = {**os.environ, **VERSOES[versao]}
    log = (RESULTADOS / f"servidor_{versao}.log").open("w", encoding="utf-8")
    print(f"\n=== Subindo o backend como {versao}: {VERSOES[versao]}")
    servidor = subprocess.Popen([sys.executable, "-m", "uvicorn", "main:app", "--port", "8000"],
                                cwd=BASE, env=env, stdout=log, stderr=subprocess.STDOUT)
    try:
        for _ in range(90):
            if servidor.poll() is not None:
                print(f"O servidor parou ao subir. Veja results/servidor_{versao}.log")
                return 1
            if no_ar():
                break
            time.sleep(1)
        else:
            print("O servidor não ficou no ar em 90 s.")
            return 1
        # Aquecimento: a primeira pergunta carrega os modelos (embeddings e reranker) e pode demorar.
        try:
            httpx.post(f"{URL}/api/chat", json={"session_id": "aquecimento", "message": "Qual o prazo de devolução?"}, timeout=300.0)
        except httpx.HTTPError as erro:
            print(f"Aquecimento falhou ({type(erro).__name__}); sigo mesmo assim.")
        return tarefa(env)
    finally:
        servidor.terminate()
        try:
            servidor.wait(timeout=20)
        except subprocess.TimeoutExpired:
            servidor.kill()
        log.close()
        time.sleep(2)  # dá tempo de o Qdrant local liberar a pasta


def respostas() -> int:
    if no_ar():
        print("Já existe um servidor na porta 8000. Pare o uvicorn (Ctrl+C no terminal dele) e rode de novo.")
        return 1
    if not conferir_llm():
        return 1
    RESULTADOS.mkdir(exist_ok=True)

    if com_servidor("v2", lambda env: py("rodar_teste.py", "--versao", "v2", "--perguntas", "golden", env=env)):
        return 1
    if com_servidor("v3", lambda env: py("rodar_teste.py", "--versao", "v3", env=env)):
        return 1

    # As métricas por regra não usam o servidor, mas leem a mesma configuração de cada versão.
    for versao in ("v2", "v3"):
        env = {**os.environ, **VERSOES[versao]}
        args = ["avaliar_respostas.py", "--versao", versao, "--salvar", str(METRICAS[versao])]
        if versao == "v2":
            args += ["--teste", str(TESTES["v2"])]
        if py(*args, env=env):
            return 1
    print("\nPronto. Próximo passo: python juiz.py calibrar --amostra 10")
    return 0


def juiz() -> int:
    for versao in ("v2", "v3"):
        if not TESTES[versao].exists() or not METRICAS[versao].exists():
            print(f"Falta {TESTES[versao].name} ou {METRICAS[versao].name}. Rode antes: python entrega_v3.py respostas")
            return 1
    for versao in ("v2", "v3"):
        if py("juiz.py", "avaliar", "--teste", str(TESTES[versao]), "--salvar", str(METRICAS[versao])):
            return 1
    codigo = py("regressao.py", "--baseline", str(METRICAS["v2"]), "--nova", str(METRICAS["v3"]))
    print(f"\nCódigo de saída do regressao.py: {codigo}  (0 = liberado, 1 = bloqueado)")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Medição da entrega do agente v3 (v2 x v3 no mesmo golden)")
    parser.add_argument("etapa", choices=["respostas", "juiz"])
    args = parser.parse_args()
    return respostas() if args.etapa == "respostas" else juiz()


if __name__ == "__main__":
    sys.exit(main())
