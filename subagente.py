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

TOOLS_SUBAGENTE = [
    tools.ler_arquivo,
    tools.listar_pasta,
    tools.criar_arquivo,
    tools.criar_pasta,
    tools.edicao_precisa,
    tools.resposta_subagentler_estruturada
]

llm_subagente = llm2.bind_tools(TOOLS_SUBAGENTE, tool_choice="required", parallel_tool_calls=False)

def no_inicio(state: SubAgentState):
    prompt = [
        SystemMessage(content=(
            "Voce é um subagente generalista para tarefas de arquivos e pastas.\n"
            "Atenda ao comando usando suas tools para inspecionar, ler, criar ou editar arquivos e pastas conforme necessário.\n"
            "Antes de editar um arquivo existente, leia-o e use edicao_precisa com um trecho antigo único.\n"
            "Use criar_arquivo para criar ou substituir o conteúdo de um arquivo e criar_pasta para criar pastas.\n"
            "Trabalhe somente nos arquivos e pastas solicitados; não execute código/comandos e não crie outros subagentes.\n"
            "Quando concluir, chame resposta_subagentler_estruturada sozinha, resumindo o que foi feito e o resultado."
        )),
        HumanMessage(content=state["comando"])
    ] + state["messages"]

    resposta = llm_subagente.invoke(prompt)

    return {"messages": [resposta]}

def rotear(state: SubAgentState):
    ultima = state["messages"][-1]
    nomes = [chamada['name'] for chamada in ultima.tool_calls]
    if nomes == ["resposta_subagentler_estruturada"]:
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
builder.add_node("tools", ToolNode(TOOLS_SUBAGENTE))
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
