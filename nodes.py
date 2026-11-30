import llm
from schermas import State
from tools import TOOLS_EXECUCAO, TOOLS_REVISAO
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage
from langgraph.prebuilt import ToolNode
from langgraph.types import Overwrite


def no_inicio(state: State) -> dict:
    return {
        "iteracoes_globais": 3,
        "lista_trabalho": [],
        "lista_revisoes": []
    }

def no_planejador(state: State) -> dict:
    prompt = [
        SystemMessage(content=llm.system_prompt),
        HumanMessage(content=(
            f"Voce é o Planejador\n"
            f"a entrada/prompt do usuario é {state['prompt']}\n"
            f"Historico: {state['historico'] or "nenhum(primeiro turno)"}"
            f"crie uma plano para o executor\n"
            f"divida o plano em sequencias objetivas e logicas(inspecione antes de assumir, tenha comportamento proativo e tals)\n"
            f"tool disponiveis para o executor (leve em consideração para criar o plano, não crie planos que o executor não pode executar)\n"
            f"- execute_code (executa codigo python qualquer, salva memoria entre execuçoes, retorna stdout e erros)\n"
            f"- ler/criar_arquivo (cria e le arquivos)\n"
            f"- ler_criar_pasta (cria e le pastas)\n"
        ))
    ]
    planejador = llm.llm_planejador
    resposta = planejador.invoke(prompt)
    print(f"MARIA(planejador): {resposta.retorno}")
    return {
        "plano": resposta.plano
    }

def no_executor(state: State) -> dict:
    prompt = [
        SystemMessage(content=llm.system_prompt),
        HumanMessage(content=(
            f"Papel: Executor\n"
            f"tarefa: {state['prompt']}\n"
            f"Plano: {state['plano']}\n"
            f"Historico: {state['historico'] or "nenhum(primeiro turno)"}"
            f"lista de revisoes: {state['lista_revisoes'] or "nenhum(primeiro turno)"}"
            f"SEMPRE valide seu trabalho no final, confira a existencia e o conteudo de todos seus arquivos\n"
            f"- execute_code (executa codigo python qualquer, salva memoria entre execuçoes, retorna stdout e erros, evite usar essa ferramente pra criar arquivos)\n"
            f"- ler/criar_arquivo (cria e le arquivos, prefira sempre usar a tool criar_arquivos do que criar arquivos diretamente com codigo python)\n"
            f"- ler_criar_pasta (cria e le pastas)\n"
            f"resposta_executor_estruturada: devolve o resultado de forma estruturada, use essa quando finalizar o trabalho\n"
            f"sempre chame alguma ferramenta, obrigatoriamente"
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
            f"Revisor não retornou tool_calls"
        )
    
    print(f"LOGS: Tool chamada: {resposta.tool_calls[0]['name']}")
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
    print(f"MARIA(executor): {mensagem}")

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
            f"tarefa: {state['prompt']}\n"
            f"Plano: {state['plano']}\n"
            f"Historico: {state['historico'] or "nenhum(primeiro turno)"}"
            f"o que ja foi feito pelo executor: {state['lista_trabalho']}"
            f"Iteraçoes restantes globais: {state['iteracoes_globais']}\n"
            f"itere se trabalho mal feito, lembre-se, use suas tools para conferir arquivos criados pelo executor, aja como um auditor desconfiado e rigoroso\n"
            f"sempre use suas tools para conferir arquivos em disco, não confie na resposta do executor\n"
            f"so chame resposta_revisor_estruturada apos conferir todos os arquivos com suas tools, seja rigosoro e exigente\n"
            f"voce tem 3 tools\n"
            f"execute_code (executa codigo python, use apenas para conferir trabalho e fazer baterias de teste, nunca para refazer trabalho do executor)\n"
            f"ler pastas/arquivos (ele le pastas e arquivos, para conferir o que foi feito)\n"
            f"chame obrigatoriamente alguma ferramenta"
        ))
    ] + state["msg_revisor"]
    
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

    print(f"LOGS: Tool chamada: {resposta.tool_calls[0]['name']}")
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
    print(f"MARIA (revisor): {retorno}")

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
    print(f"MARIA: {state['lista_trabalho'][-1]}")
    print("Espero que tenha gostado mesmo nosso agente! ele agora não é tao primitivo assim 🥹🥹")
    return

