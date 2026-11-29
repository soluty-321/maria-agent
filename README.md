# M.A.R.I.A. v0.0.4
## Seu assistente pessoal alimentado por IA

M.A.R.I.A. (acronimo para Mecanismo Autonomo e Responsivo de Inteligencia Artificial) é um assistente pessoal baseado em inteligencia artificial baseado em grafos de estado.
Atualmente utilizando *langgraph* e modelos da *OpenAI*.

Diferentemente de ChatBots, M.A.R.I.A. resolve pedidos atraves de um fluxo estruturado de planajamento, execucao, revisao e iteracao.

## Como usar (linux)

clone o repositorio

```bash
git clone https://github.com/soluty-321/maria-agent
cd maria-agent
```

crie um ambiente virtual (recomendado)

```bash
python -m venv venv
source venv/bin/activate
```

instale as dependencias

```bash
pip install -r requirements.txt
```

configure sua chave da *OpenAI*

```bash
export OPENAI_API_KEY="sua chave"
```

execute o agente

```bash
python maria.py
```
## Novidades da 0.0.4

1. Adicionado novas Tools, agora temos tools de ler e criar arquivos e listar e criar pastas
2. Schema pydantic do revisor foi tranformado numa tool
3. Revisor tambem tem tools, ele pode conferir trabalho do no do executor
4. Retirado auto-iteração do executor (executor com ele mesmo)
5. mudanças pra responses API e uso de reasoning effort

## Problemas
Durante testes com a familia de modelos gpt-6 (especificamente uma compinação hibrada com gpt-6-luna e gpt-6.1-terra), em turnos avançados, a API retornava sem tool call chamada e explodia o grafo, mesmo com tool_choice="required"
Causa não identificada, em turnos pequenos só com o gpt-5.4-mini e gpt-6-luna não houve esse erro

Desenvolvido por soluty-321, espero que gostem!