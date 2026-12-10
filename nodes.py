import llm
from schermas import State
from tools import TOOLS_EXECUCAO, TOOLS_PLANEJAMENTO, TOOLS_REVISAO, resposta_executor_estruturada
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage
from langgraph.prebuilt import ToolNode
from langgraph.types import Overwrite, Command
from langgraph.graph import END
from rich.markdown import Markdown
from rich import print
from rich.panel import Panel
from rich.align import Align
from utils import exibir_maria

def exibir_log(agente: str, tool_name: str, cor: str = "yellow"):
    texto = f"[dim][{cor}]{agente}[/{cor}]: [italic]{tool_name}[/italic][/dim]"
    print(Align.right(texto))

def no_inicio(state: State) -> dict:
    return {
        "iteracoes_globais": 2,
        "lista_trabalho": [],
        "lista_revisoes": []
    }

def no_planejador(state: State) -> dict:
    prompt = [
        SystemMessage(content=llm.system_prompt),
        HumanMessage(content=(
            f"Voce é o Planejador\n"
            f"crie uma plano para o executor\n"
            f"divida o plano em sequencias objetivas e logicas(inspecione antes de assumir, tenha comportamento proativo e tals)\n"
            f"tools que voce pode usar\n"
            f"- listar_pasta e ler_arquivo\n"
            f"pedir_confirmaçao (pra criar um plano em conjunto com o usuario, uma tool bem recomendada)"
            f"tool disponiveis para o executor (leve em consideração para criar o plano, não crie planos que o executor não pode executar)\n"
            f"- execute_code (executa codigo python qualquer, salva memoria entre execuçoes, retorna stdout e erros)\n"
            f"- ler/criar_arquivo (cria e le arquivos)\n"
            f"- ler/criar_pasta (cria e le pastas)\n"
            f"- execute_bash (executa bash no shell local, trunca saida maior que 2000)"
            f"- pedir_confirmação (pede pro usuario alguma informação faltante)"
            f"O contexto (arquivo MARIA.md): {state['contexto'] or "sem MARIA.md"}"
            f"Historico: {state['historico'] or "nenhum(primeiro turno)"}"
            f"a entrada/prompt do usuario é {state['prompt']}\n"
        ))
    ] + state["msg_planejador"]
    planejador = llm.llm_planejador
    resposta = planejador.invoke(prompt)
    exibir_log("Planejador", resposta.tool_calls[0]['name'], "yellow")
    return {
        "msg_planejador": [resposta]
    }

def no_rotear_apos_planejador(state: State) -> dict:
    ultima = state['msg_planejador'][-1]
    nome = ultima.tool_calls[0]['name']
    if nome == "resposta_planejador_estruturada":
        return "processar_resposta"
    else:
        return "tools"

tool_node_planejador = ToolNode(TOOLS_PLANEJAMENTO, messages_key="msg_planejador")

def processar_resposta_planejador(state: State) -> dict:
    ultima = state["msg_planejador"][-1]
    argumentos = ultima.tool_calls[0]["args"]

    mensagem = argumentos['retorno']
    exibir_maria(mensagem, "Planejador", "blue")

    plano = argumentos["plano"]
    return {
        "msg_planejador": Overwrite([]),
        "plano": plano
    }

def no_executor(state: State) -> dict:
    prompt = [
        SystemMessage(content=llm.system_prompt),
        HumanMessage(content=(
            f"Papel: Executor\n"
            f"SEMPRE valide seu trabalho no final, confira a existencia e o conteudo de todos seus arquivos\n"
            f"- execute_code (executa codigo python qualquer, salva memoria entre execuçoes, retorna stdout e erros, evite usar essa ferramente pra criar arquivos)\n"
            f"- ler/criar_arquivo (cria e le arquivos, prefira sempre usar a tool criar_arquivos do que criar arquivos diretamente com codigo python)\n"
            f"- ler_criar_pasta (cria e le pastas)\n"
            f"- execute_bash (executa bash no shell local, trunca saida maior que 2000)"
            f"- pedir_confirmação (pede pro usuario alguma informação faltante)"
            f"- edicao precisa (edita um treço de um arquivo dado o antigo)"
            f"- criar subagente generalista (pode ler, criar e editar arquivos e pastas usando suas tools; não cria outros subagentes)"
            f"resposta_executor_estruturada: devolve o resultado de forma estruturada, use essa quando finalizar o trabalho\n(se for chamar essa tool, sempre chame ela sozinha)"
            f"sempre chame alguma ferramenta, obrigatoriamente\n"
            f"voce deve chamar subagentes sempre que necessario\n"
            f"NÃO ALTERE NO ARQUIVO MARIA.md"
            f"O contexto (arquivo MARIA.md): {state['contexto'] or "sem MARIA.md"}"
            f"Historico: {state['historico'] or "nenhum(primeiro turno)"}"
            f"tarefa: {state['prompt']}\n"
            f"Plano: {state['plano']}\n"
            f"lista de revisoes: {state['lista_revisoes'] or "nenhum(primeiro turno)"}"
        ))
    ] + state["msg_executor"]
    executor = llm.llm_executor
    resposta = executor.invoke(prompt)
    if not resposta.tool_calls:
        print("SEM TOOL CALL")
        print("Tipo:", type(resposta).__name__)
        print("Quantidade de caracteres:", len(str(resposta.content)))
        print("Quantidade de tool calls:", len(resposta.tool_calls))
        print("Metadados:", list(resposta.response_metadata.keys()))
        raise RuntimeError(
            f"Executor não retornou tool_calls"
        )
    
    exibir_log("Executor", resposta.tool_calls[0]['name'], "yellow")
    return {
        "msg_executor": [resposta]
    }

def no_rotear_apos_executor(state: State) -> dict:
    ultima = state['msg_executor'][-1]
    nome = ultima.tool_calls[0]['name']
    if nome == "resposta_executor_estruturada":
        return "processar_resposta"
    else:
        return "tools"

tool_node_executor = ToolNode(TOOLS_EXECUCAO, messages_key="msg_executor")
tool_node_revisor = ToolNode(TOOLS_REVISAO, messages_key="msg_revisor")

def processar_resposta_executor(state: State) -> dict:
    ultima = state["msg_executor"][-1]
    argumentos = ultima.tool_calls[0]["args"]

    mensagem = argumentos['retorno']
    exibir_maria(mensagem, "Executor", "yellow")

    trabalho = argumentos['trabalho']
    return {
        "msg_executor": Overwrite([]),
        "lista_trabalho": [trabalho]
    }

def no_revisor(state: State) -> dict:
    prompt = [
        SystemMessage(content=llm.system_prompt),
        HumanMessage(content=(
            f"Papel: Revisor\n"
            f"itere se trabalho mal feito, lembre-se, use suas tools para conferir arquivos criados pelo executor, aja como um auditor desconfiado e rigoroso\n"
            f"sempre use suas tools para conferir arquivos em disco, não confie na resposta do executor\n"
            f"so chame resposta_revisor_estruturada apos conferir todos os arquivos com suas tools, seja rigosoro e exigente\n"
            f"voce tem 3 tools\n"
            f"execute_code (executa codigo python, use apenas para conferir trabalho e fazer baterias de teste, nunca para refazer trabalho do executor)\n"
            f"ler pastas/arquivos (ele le pastas e arquivos, para conferir o que foi feito)\n"
            f"- execute_bash (executa bash no shell local, trunca saida maior que 2000)"
            f"chame obrigatoriamente alguma ferramenta"
            f"O contexto (arquivo MARIA.md): {state['contexto'] or "sem MARIA.md"}"
            f"Historico: {state['historico'] or "nenhum(primeiro turno)"}"
            f"tarefa: {state['prompt']}\n"
            f"Plano: {state['plano']}\n"
            f"o que ja foi feito pelo executor: {state['lista_trabalho']}"
            f"Iteraçoes restantes globais: {state['iteracoes_globais']}\n"
        ))
    ] + state["msg_revisor"]

    if state["iteracoes_globais"] <= 0:
        exibir_maria(state["lista_trabalho"][-1], cor="green")
        Command(
            goto=END,
            update={"resumo_turno": f"{state["lista_trabalho"][-1]}, cancelado por falta de iteracao\n"}
        )
    revisor = llm.llm_revisor
    resposta = revisor.invoke(prompt)
    if not resposta.tool_calls:
        print("SEM TOOL CALL")
        print("Tipo:", type(resposta).__name__)
        print("Quantidade de caracteres:", len(str(resposta.content)))
        print("Quantidade de tool calls:", len(resposta.tool_calls))
        print("Metadados:", list(resposta.response_metadata.keys()))
        raise RuntimeError(
            f"Revisor não retornou tool_calls"
        )

    exibir_log("Revisor", resposta.tool_calls[0]['name'], "magenta")
    return {
        "msg_revisor": [resposta]
    }

def processar_apos_revisor(state: State):
    ultima = state['msg_revisor'][-1]
    nome = ultima.tool_calls[0]['name']
    if nome == "resposta_revisor_estruturada":
        return "processar_resposta"
    else:
        return "tools"

def processar_resposta_revisor(state: State):
    ultima = state['msg_revisor'][-1]
    argumentos = ultima.tool_calls[0]["args"]

    retorno = argumentos["retorno"]
    exibir_maria(retorno, "Revisor", "magenta")
    revisao = argumentos["revisao"]
    iterar = argumentos["iterar"]
    resumo = argumentos["resumo"]

    if iterar and state["iteracoes_globais"] > 0:
        return {
            "msg_revisor": Overwrite([]),
            "iteracoes_globais": state["iteracoes_globais"] - 1,
            "revisor_quer_iterar": True,
            "lista_revisoes": [revisao]
        }
    else:
        return {
            "msg_revisor": Overwrite([]),
            "revisor_quer_iterar": False,
            "lista_revisoes": [revisao],
            "resumo_turno": resumo
        }


def rotear_revisor(state: State):
    if state['revisor_quer_iterar']:
        return "executor"
    else:
        return "final"

def final(state: State):
    nao_formatado = state['lista_trabalho'][-1]
    exibir_maria(nao_formatado, cor="green")
    return

