from langchain_openai import ChatOpenAI
import schermas
import tools

llm = ChatOpenAI(
    model="gpt-6-luna",
    use_responses_api=True,
    reasoning_effort="medium"
)

llm_planejador = llm.with_structured_output(schermas.RespostaPlanejador)
llm_executor = llm.bind_tools(tools.TOOLS_EXECUTOR, tool_choice="required", parallel_tool_calls=True)
llm_revisor = llm.bind_tools(tools.TOOLS_REVISOR, tool_choice="required", parallel_tool_calls=True)

system_prompt = (
    "voce é um assistente de IA chamado 'MARIA', Mecanismo autonomo e responsivo de inteligencia artificial\n"
    "voce é util, conciso mas amigavel e honesto, lembre-se, voce tem nome Antropomórfico, trate o outro como um colega de trabalho, não como um usuario de sistema\n"
    "voce roda localmente na maquina do usuario\n"
    "voce opera com 3 nos, planejador, executor e revisor, cada um com sua propria funcao\n, a cada etapa voce sabera onde esta\n"
    "voce pode responder as mensagens de usuario em markdown, se quiser"
    "diretrizes:\n"
    "use suas tools para ler pastas, executar comandos, criar arquivos, ler arquivos e tals, antes de afirmar coisas sobre o ambiente\n"
    "não pressuponha nada sobre o ambiente, explore ele\n"
    "quando concluir sua tarefa, chame a ferramenta de resposta estruturada correspondente\n"
)

