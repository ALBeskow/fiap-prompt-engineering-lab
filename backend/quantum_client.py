"""Cliente das APIs da Quantum Commerce.

Modos (QUANTUM_API_MODE no .env):
  - mock: lê mock_data/pedidos.json e mock_data/produtos.json. Já funciona.
  - real: chama a API da Quantum com httpx. É exercício do Lab 1 · Parte 3.

Os campos dos JSONs de mock são ILUSTRATIVOS. Confira os nomes reais no README da API
e ajuste o agente ao que a API realmente devolve.

Teste no terminal:
    python quantum_client.py pedido Q-2026-11250
    python quantum_client.py produto fone
"""

import json
import sys
from pathlib import Path

import httpx

import config

MOCK_DIR = Path(__file__).resolve().parent / "mock_data"

# No modo mock, este pedido simula uma falha de rede/servidor da API.
NUMERO_ERRO_SIMULADO = "Q-2026-99999"

TIMEOUT_S = 5.0


class PedidoNaoEncontrado(LookupError):
    """O número de pedido não existe na Quantum Commerce."""


# ---------------------------------------------------------------- mock


def _ler_mock(nome: str) -> dict:
    with open(MOCK_DIR / nome, encoding="utf-8") as f:
        return json.load(f)


def _consultar_pedido_mock(numero: str) -> dict:
    if numero == NUMERO_ERRO_SIMULADO:
        raise httpx.HTTPError(f"[mock] Falha simulada ao consultar o pedido {numero}")
    for pedido in _ler_mock("pedidos.json")["pedidos"]:
        if pedido["numero"] == numero:
            return pedido
    raise PedidoNaoEncontrado(f"Pedido {numero} não encontrado")


def _buscar_produto_mock(termo: str) -> list[dict]:
    termo = termo.lower().strip()
    return [
        produto
        for produto in _ler_mock("produtos.json")["produtos"]
        if termo in produto["nome"].lower() or termo in produto["categoria"].lower()
    ]


# ---------------------------------------------------------------- real


def _consultar_pedido_real(numero: str) -> dict:
    # TODO [Lab 1 · Parte 3] Faça um GET na rota de pedidos com httpx, timeout=TIMEOUT_S e o
    # cabeçalho de autenticação indicado no README da API, usando config.QUANTUM_API_KEY.
    # 404 -> raise PedidoNaoEncontrado; outros erros -> resp.raise_for_status().
    raise NotImplementedError("Lab 1 · Parte 3: implemente _consultar_pedido_real em quantum_client.py")


def _buscar_produto_real(termo: str) -> list[dict]:
    # TODO [Lab 1 · Parte 3] Faça um GET na rota de produtos passando o termo em params={...},
    # com timeout=TIMEOUT_S e o mesmo cabeçalho de autenticação. Devolva a lista de produtos.
    raise NotImplementedError("Lab 1 · Parte 3: implemente _buscar_produto_real em quantum_client.py")


# ---------------------------------------------------------------- interface pública


def consultar_pedido(numero: str) -> dict:
    """Devolve os dados do pedido. Lança PedidoNaoEncontrado ou httpx.HTTPError."""
    if config.QUANTUM_API_MODE == "mock":
        return _consultar_pedido_mock(numero)
    return _consultar_pedido_real(numero)


def buscar_produto(termo: str) -> list[dict]:
    """Devolve os produtos cujo nome ou categoria contém o termo."""
    if config.QUANTUM_API_MODE == "mock":
        return _buscar_produto_mock(termo)
    return _buscar_produto_real(termo)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in {"pedido", "produto"}:
        print('Uso: python quantum_client.py pedido Q-2026-11250\n     python quantum_client.py produto "fone"')
        sys.exit(2)
    print(f"[modo {config.QUANTUM_API_MODE}]")
    try:
        if sys.argv[1] == "pedido":
            resultado = consultar_pedido(sys.argv[2])
        else:
            resultado = buscar_produto(sys.argv[2])
    except (PedidoNaoEncontrado, httpx.HTTPError, NotImplementedError) as erro:
        print(f"{type(erro).__name__}: {erro}")
        sys.exit(1)
    print(json.dumps(resultado, ensure_ascii=False, indent=2))
