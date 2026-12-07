from rich.panel import Panel
from rich.markdown import Markdown
from rich.align import Align
from rich import print

def exibir_maria(texto: str, papel: str = "", cor: str = "cyan"):
    titulo = f"[bold {cor}]MARIA ({papel})[/bold {cor}]" if papel else f"[bold {cor}]MARIA[/bold {cor}]"
    
    painel = Panel(
        Markdown(texto),
        title=titulo,
        title_align="right",
        border_style=cor,
        expand=False
    )
    print(Align.right(painel))