#M.A.R.I.A. Agent v0.0.5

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
historico = ""

print("Bem vindo ao MARIA(mecanismo autonomo e responsivo de intelegencia artificial), o que vamos fazer hoje?(digite 'sair' para sair")
while True:
    prompt = input("\nvoce: ")

    if prompt.strip().lower() in ("sair", "exit", "quit"):
        break

    resultado = graph.invoke({"prompt": prompt, "historico": historico})

    resumo = (
        f"o que foi pedido: {resultado['prompt']}\n"
        f"o que voce fez: {resultado['lista_trabalho'][-1]}\n"
        f"o que deixaram de mensagem{resultado['resumo_turno']}\n"
    )

    historico += f"\n\n---{resumo}"


