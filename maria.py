#M.A.R.I.A. Agent v0.0.6

from rich.console import Console
from rich.panel import Panel
from rich.align import Align
from rich import print
import readline
import os
import nodes
import tools
from schermas import State
from langgraph.graph import START, END, StateGraph
from init import grafo_init

def imprimir(mensagem: str):
    texto = Panel(
        mensagem,
        title="[bold cyan]MARIA[/bold cyan]",
        border_style="cyan",
        expand=False
    )
    print(Align.right(texto))

builder = StateGraph(State)

builder.add_node("inicio", nodes.no_inicio)
builder.add_node("planejador", nodes.no_planejador)
builder.add_node("executor", nodes.no_executor)
builder.add_node("tool_executor", nodes.tool_node_executor)
builder.add_node("tool_revisor", nodes.tool_node_revisor)
builder.add_node("tool_planejador", nodes.tool_node_planejador)
builder.add_node("processar_executor", nodes.processar_resposta_executor)
builder.add_node("processar_revisor", nodes.processar_resposta_revisor)
builder.add_node("processar_planejador", nodes.processar_resposta_planejador)
builder.add_node("revisor", nodes.no_revisor)
builder.add_node("final", nodes.final)


builder.add_edge(START, "inicio")
builder.add_edge("inicio", "planejador")

builder.add_conditional_edges(
    "planejador",
    nodes.no_rotear_apos_planejador,
    {
        "tools": "tool_planejador",
        "processar_resposta": "processar_planejador"
    }
)

builder.add_edge("tool_planejador", "planejador")
builder.add_edge("processar_planejador", "executor")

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

#fim do grafo
#
#
#

console = Console()

painel = Panel(
    "Bem vindo ao MARIA(mecanismo autonomo e responsivo de intelegencia artificial), o que vamos fazer hoje?(digite 'sair' para sair)",
    title="[bold cyan]M.A.R.I.A. Agent v0.0.6[/bold cyan]",
    border_style="cyan",
    padding=(1, 2),
)

historico = ""
os.system("clear")
console.print(painel)
while True:
    prompt = console.input("[bold purple]voce: [/bold purple]")

    if prompt.strip().lower().startswith("/"):
        parte = prompt.strip().lower()
        if parte == "/limpar" or parte == "/clear":
            imprimir("Limpando historico...")
            historico = ""
            tools.memoria = {}
            imprimir("janela de contexto limpa!")
        elif parte == "/historico":
            imprimir(historico or "sem historico")
        elif parte == "/ajuda" or parte == "/help":
            imprimir("Comandos: /ajuda, /limpar, /historico, /init")
        elif parte == "/init":
            imprimir("Iniciando recomhecimento do workspace...")
            grafo_init.invoke({"prompt": "gere o MARIA.md para o projeto"})
        else:
            imprimir("Comando não encontrado, digite /help pra ver os comandos")


    elif prompt.strip().lower() in ("sair", "exit", "quit"):
        imprimir("Espero que tenha gostado mesmo nosso agente! ele agora não é tao primitivo assim 🥹🥹")
        break

    else:
        try:
            contexto_md = ""
            if os.path.exists("MARIA.md"):
                with open("MARIA.md", "r", encoding="utf-8") as f:
                    contexto_md = f"contexto do projeto: {f.read()}"

            resultado = graph.invoke({"prompt": prompt, "historico": historico, "contexto": contexto_md})

            resumo = (
                f"o que foi pedido: {resultado['prompt']}\n"
                f"o que voce fez: {resultado['lista_trabalho'][-1]}\n"
                f"o que deixaram de mensagem{resultado['resumo_turno']}\n"
            )

            historico += f"\n\n---{resumo}"
        except KeyboardInterrupt:
            console.print(Align.right(Panel(
                    "Cancelando turno...",
                    title="[bold red]MARIA[/bold red]",
                    expand=False
                )
            )
        )


