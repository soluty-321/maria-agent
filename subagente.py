from typing import TypedDict, Annotated
from operator import add
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langgraph.graph import START, END, StateGraph
from langgraph.prebuilt import ToolNode
import tools
from base_llm import llm as llm2

class SubAgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add]
    comando: str
    retorno: str

TOOLS_SUBAGENTLER = [
    tools.ler_arquivo,
    tools.listar_pasta
]

TOOLS_SUBAGENTLEITURA = [
    tools.ler_arquivo,
    tools.listar_pasta,
    tools.resposta_subagentler_estruturada
]

llm_subagent_ler = llm2.bind_tools(TOOLS_SUBAGENTLEITURA, tool_choice="required", parallel_tool_calls=True)

def no_inicio(state: SubAgentState):
    prompt = [
        SystemMessage(content=(
            "voce é o subagente de leitura e resumo de arquivos\n"
            "use suas tools para ler arquivos e listas partes e faça o resumo como foi pedido\n"
            "voce só tem tools de leitura de arquivos e pastas, use elas sabiamente\n"
            "ao final. chame a tool de resposta estruturada sozinha, apos chamar ela, o fluxo não volta a voce"
        )),
        HumanMessage(content=state["comando"])
    ] + state["messages"]

    resposta = llm_subagent_ler.invoke(prompt)

    return {"messages": [resposta]}

def rotear(state: SubAgentState):
    ultima = state["messages"][-1]
    nome = ultima.tool_calls[0]['name']
    if nome == "resposta_subagentler_estruturada":
        return "processar"
    else:
        return "tools"

def processar(state: SubAgentState):
    ultima = state["messages"][-1]
    argumentos = ultima.tool_calls[0]['args']

    resumo = argumentos['resumo']
    return {"retorno": resumo}

builder = StateGraph(SubAgentState)

builder.add_node("inicio", no_inicio)
builder.add_node("tools", ToolNode(TOOLS_SUBAGENTLER))
builder.add_node("fim", processar)

builder.add_edge(START, "inicio")
builder.add_conditional_edges(
    "inicio",
    rotear,
    {
        "processar": "fim",
        "tools": "tools"
    }
)

builder.add_edge("tools", "inicio")
builder.add_edge("fim", END)

graph_subagent = builder.compile()