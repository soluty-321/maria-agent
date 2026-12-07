from typing import TypedDict, Annotated
from operator import add
from langchain_core.messages import BaseMessage


class State(TypedDict):
    #prompt do usuario
    prompt: str

    #plano do planejador
    plano: str

    #executor
    lista_trabalho: Annotated[list[str], add]

    #revisor
    iteracoes_globais: int
    lista_revisoes: Annotated[list[str], add]
    revisor_quer_iterar: bool

    #mensagens gerais
    msg_revisor: Annotated[list[BaseMessage], add]
    msg_executor: Annotated[list[BaseMessage], add]
    msg_planejador: Annotated[list[BaseMessage], add]

    #retorno
    historico: str
    resumo_turno: str

    #contexto
    contexto: str

    







