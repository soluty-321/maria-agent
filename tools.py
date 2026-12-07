import traceback
from langchain_core.tools import tool
from typing import Annotated
import sys
import io
import os
import subprocess
from rich.console import Console
from rich.panel import Panel
from rich.align import Align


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
def execute_bash(comando: str) -> str:
    """executa codigo bash no terminal"""
    try:
        res = subprocess.run(
            comando,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30
        )

        saida = (res.stdout + res.stderr).strip() or "nao teve saida"
        if len(saida) > 2000:
            return f"[truncado]\n {saida[-2000:]}"
        return saida
    except Exception as e:
        return f"erro: {e}"

@tool
def edicao_precisa(caminho: str, codigo_antigo: str, codigo_novo: str) -> str:
    """edita um arquivo de forma precisa, dado o treço antigo e o novo"""
    with open(caminho, "r", encoding="utf-8") as f:
        conteudo = f.read()

    ocorrencias = conteudo.count(codigo_antigo)
    if ocorrencias == 0:
        return "Erro: trecho_antigo não encontrado. Leia o arquivo antes para copiar o texto exato."
    if ocorrencias > 1:
        return f"Erro: trecho_antigo aparece {ocorrencias} vezes. Forneça mais contexto ao redor para ser único."

    novo_conteudo = conteudo.replace(codigo_antigo, codigo_novo, 1)
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(novo_conteudo)

    return "Arquivo editado com sucesso."

@tool
def pedir_confirmacao(pedido: str) -> str:
    """faz uma pergunta ao usuario e devolve o que ele responder, util para resolver ambiguidades e pedir informaçoes"""
    console = Console()
    console.print(Align.right(Panel(
        pedido,
        title="[bold red]MARIA: questionamento[/bold red]",
        expand=False
    )))
    resposta = console.input("[bold purple]Voce: [/bold purple]")
    return resposta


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
    resumo: Annotated[str, "caso não haja mais iteraçoes ou o trabalho esteja concluido, resuma o que foi feito para entrar em contexto no proximo turno, lembre-se que essa vai ser a unica lembrança desse turno no proximo, faça um resumo curto e util sobre o que foi feito no geral, não sobre as auditorias que voce fez"]
) -> str:
    """resposta estruturada do revisor, não executa nada diretamente, chame quando a revisao for concluida ou não precisar chamar nenhuma outra tool"""
    return "retorno recebido"

@tool
def resposta_planejador_estruturada(
    plano: Annotated[str, "o plano"],
    retorno: Annotated[str, "um retorno ao usuario pra saber o que vocce fez"]
) -> str:
    """resposta estruturada do planejador, não executa nada diretamente, chame quando o plano for construido"""
    return "retorno recebido"

@tool
def resposta_init_estruturada(
    retorno: Annotated[str, "retorno pro usuario saber o que voce fez"]
) -> str:
    """resposta estruturada do init, não faz nada diretamente, chame quando o trabalho estiver concluido"""
    return "retorno recebido"

@tool
def resposta_subagentler_estruturada(
    resumo: Annotated[str, "texto resumido sobre o que voce leu"]
) -> str:
    """resposta estruturada do subagente de leitura, não faz nada diretamente, chame quando o trabalho for concluido"""
    return "retorno recebido"


from subagente import graph_subagent

@tool
def criar_subagente_leitura(comando: str) -> str:
    """cria um subagente para ler e resumir o repositorio, seja bem especifico com o comando dado para o subagent fazer um resumo util"""
    try:
        resposta = graph_subagent.invoke({"comando": comando})
        retorno = resposta['retorno']
        return retorno
    except Exception as e:
        return f"algo deu errado: {e}"
    
TOOLS_EXECUCAO = [execute_code, listar_pasta, ler_arquivo, criar_arquivo, criar_pasta, execute_bash, pedir_confirmacao, edicao_precisa, criar_subagente_leitura]                    
TOOLS_EXECUTOR = [execute_code, listar_pasta, ler_arquivo, criar_arquivo, criar_pasta, resposta_executor_estruturada, execute_bash, pedir_confirmacao, edicao_precisa, criar_subagente_leitura]
TOOLS_REVISAO = [listar_pasta, ler_arquivo, execute_code, execute_bash]
TOOLS_REVISOR = [listar_pasta, ler_arquivo, execute_code, resposta_revisor_estruturada, execute_bash]
TOOLS_PLANEJAMENTO = [listar_pasta, ler_arquivo, pedir_confirmacao]
TOOLS_PLANEJADOR = [listar_pasta, ler_arquivo, pedir_confirmacao, resposta_planejador_estruturada]
