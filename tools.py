import traceback

from langchain_core.tools import tool
from typing import Annotated
import sys
import io
import os

memoria = {}

@tool
def execute_code(code: str) -> str:
    """Executa o código Python fornecido e retorna a saída ou erros."""
    # Redireciona stdout para capturar a saída do código
    old_stdout = sys.stdout
    old_stderr = sys.stderr 
    new_stdout = io.StringIO()
    sys.stdout = new_stdout
    sys.stderr = new_stdout

    try:
        exec(code, memoria)  
        output = new_stdout.getvalue()
    except Exception:
        output = new_stdout.getvalue() + "\n" + traceback.format_exc()
    finally:
        # Restaura stdout
        sys.stdout = old_stdout
        sys.stderr = old_stderr

    return output

@tool
def listar_pasta(caminho: str = '.') -> str:
    """lista o que tem dentro de uma pasta"""
    if not os.path.exists(caminho):
        return f"{caminho} não existe"
    if not os.path.isdir(caminho):
        return f"{caminho} não é uma pasta"
    try:
        itens = os.listdir(caminho)
    except Exception as e:
        return f"falha ao ler {caminho}: {e}"
    
    if not itens:
        return f"{caminho} esta vazio"
    
    return "\n".join(itens)

@tool
def ler_arquivo(nome: str) -> str:
    """le um arquivo"""
    try:
        with open(nome, encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"erro ao ler {nome}: {e}"

@tool
def criar_arquivo(conteudo: str, caminho: str) -> str:
    """cria um arquivo com o conteudo informado"""
    try:
        with open(caminho, 'w', encoding="utf-8") as f:
            f.write(conteudo)
            return f"arquivo {caminho} criado"
    except Exception as e:
        return f"Erro ao criar arquivo {e}"

@tool
def criar_pasta(caminho: str) -> str:
    """cria uma pasta no caminho informado"""
    try:
        os.makedirs(caminho, exist_ok=True)
        return f"Pasta {caminho} criada"
    except Exception as e:
        return f"Erro ao criar pasta {caminho}: {e}"

@tool
def resposta_executor_estruturada(
    trabalho: Annotated[str, "O que voce fez"],
    retorno: Annotated[str, "um retorno simples de uma linha ao usuario para saber o que voce fez"]
) -> str:
    """retorno estruturado do executor, não executa nada diretamente, chame quando o trabalho for concluido"""
    return "retorno recebido"

@tool
def resposta_revisor_estruturada(
    revisao: Annotated[str, "sua revisão"],
    retorno: Annotated[str, "uma frase concisa para voltar ao usuario"],
    iterar: Annotated[bool, "se deseja mandar o executor fazer a terefa de novo ou não"],
    resumo: Annotated[str, "caso não haja mais iteraçoes ou o trabalho esteja concluido, resuma o que foi feito para entrar em contexto no proximo turno, lembre-se que essa vai ser a unica lembrança desse turno no proximo"]
) -> str:
    """resposta estruturada do revisor, não executa nada diretamente, chame quando a revisao for concluida ou não precisar chamar nenhuma outra tool"""
    return "retorno recebido"



TOOLS_EXECUCAO = [execute_code, listar_pasta, ler_arquivo, criar_arquivo, criar_pasta]                    
TOOLS_EXECUTOR = [execute_code, listar_pasta, ler_arquivo, criar_arquivo, criar_pasta, resposta_executor_estruturada]
TOOLS_REVISAO = [listar_pasta, ler_arquivo, execute_code]
TOOLS_REVISOR = [listar_pasta, ler_arquivo, execute_code, resposta_revisor_estruturada]