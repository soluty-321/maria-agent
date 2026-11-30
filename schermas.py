from typing import TypedDict, Annotated
from operator import add
from langchain_core.messages import BaseMessage
from pydantic import BaseModel, Field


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

    #retorno
    historico: str
    resumo_turno: str

    
class RespostaPlanejador(BaseModel):
    """Resposta do nó de planajeamento"""
    plano: str = Field(description="o plano que foi gerado para resolver a tarefa proposta, um plano completo, detalhado e util, mas conciso")
    retorno: str = Field(description="um retorno simples de uma linha ao usuario para saber o que voce fez")







