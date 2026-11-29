#M.A.R.I.A. Agent v0.0.4

import nodes
from schermas import State
from langgraph.graph import START, END, StateGraph

builder = StateGraph(State)

builder.add_node("inicio", nodes.no_inicio)
builder.add_node("planejador", nodes.no_planejador)
builder.add_node("executor", nodes.no_executor)
builder.add_node("tool_executor", nodes.tool_node_executor)
builder.add_node("tool_revisor", nodes.tool_node_revisor)
builder.add_node("processar_executor", nodes.processar_resposta_executor)
builder.add_node("processar_revisor", nodes.processar_resposta_revisor)
builder.add_node("revisor", nodes.no_revisor)
builder.add_node("final", nodes.final)


builder.add_edge(START, "inicio")
builder.add_edge("inicio", "planejador")
builder.add_edge("planejador", "executor")

builder.add_conditional_edges(
    "executor",
    nodes.no_rotear_apos_executor,
    {
        "tools": "tool_executor",
        "processar_resposta": "processar_executor"
    }
)

builder.add_edge("tool_executor", "executor")
builder.add_edge("processar_executor", "revisor")

builder.add_conditional_edges(
    "revisor",
    nodes.processar_apos_revisor,
    {
        "processar_resposta": "processar_revisor",
        "tools": "tool_revisor"
    }
)
builder.add_edge("tool_revisor", "revisor")

builder.add_conditional_edges(
    "processar_revisor",
    nodes.rotear_revisor,
    {
        "executor": "executor",
        "final": "final"
    }
)

builder.add_edge("final", END)

graph = builder.compile()

prompt = input("Bem vindo ao MARIA(mecanismo autonomo e responsivo de intelegencia artificial), o que vamos fazer hoje?\n")
graph.invoke({"prompt": prompt})
