from typing import TypedDict, Annotated
from operator import add
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langgraph.graph import START, END, StateGraph
from langgraph.prebuilt import ToolNode
import tools
from base_llm import llm as llm2
from rich import print
from rich.align import Align
from utils import exibir_maria

class InitState(TypedDict):
    messages: Annotated[list[BaseMessage], add]
    prompt: str

TOOLS_INIT = [
    tools.ler_arquivo,
    tools.listar_pasta,
    tools.pedir_confirmacao,
    tools.edicao_precisa,
    tools.criar_arquivo
]
TOOLS_INITOR = [
    tools.ler_arquivo,
    tools.listar_pasta,
    tools.pedir_confirmacao,
    tools.edicao_precisa,
    tools.resposta_init_estruturada,
    tools.criar_arquivo
]

llm_init = llm2.bind_tools(TOOLS_INITOR, tool_choice="required", parallel_tool_calls=False)

def no_init(state: InitState) -> dict:
    prompt = [
        SystemMessage(content=(
            "voce é o modelo de inicializacao do M.A.R.I.A., um agente de codigo\n"
            "sua missao é vascular e explorar o workspace pra criar (ou atualizar) um MARIA.md\n"
            "diretrizes\n"
            "use suas tools de ler e listar pastas e arquivos para explorar, caso fique com duvida, use a tool de pedir confirmação pra conversar com o usuario\n"
            "nao invente nada"
            "crie o MARIA.md conciso e tecnico, visão geral, como testar/rodar e estrutura do projetos"
        )),
        HumanMessage(content=state["prompt"])
    ] + state["messages"]

    resposta = llm_init.invoke(prompt)

    nome_tool = resposta.tool_calls[0]["name"]
    print(Align.right(f"[dim][cyan]MARIA (Init)[/cyan]: [italic]{nome_tool}[/italic][/dim]"))
    return {"messages": [resposta]}

def no_rotear_apos_init(state: InitState):
    ultima = state['messages'][-1]
    nome = ultima.tool_calls[0]['name']
    if nome == "resposta_init_estruturada":
        return "processar_resposta"
    else:
        return "tools"

def processar_resposta_init(state: InitState) -> dict:
    ultima = state['messages'][-1]
    argumentos = ultima.tool_calls[0]["args"]

    mensagem = argumentos['retorno']
    exibir_maria(mensagem, "Init", "cyan")

    return {}

builder = StateGraph(InitState)
builder.add_node("init", no_init)
builder.add_node("processar", processar_resposta_init)
builder.add_node("bloco_tools", ToolNode(TOOLS_INIT))

builder.add_edge(START, "init")
builder.add_conditional_edges(
    "init",
    no_rotear_apos_init,
    {
        "processar_resposta": "processar",
        "tools": "bloco_tools"
    }
)

builder.add_edge("processar", END)
builder.add_edge("bloco_tools", "init")

grafo_init = builder.compile()

    