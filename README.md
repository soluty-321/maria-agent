# M.A.R.I.A. v0.0.5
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

crie uma pasta para o agente trabalhar

```bash
mkdir workspace
```

construa a imagem docker

```bash
docker build -t maria-agent .
```

execute o conteiner

```bash
docker run -it --rm -e OPENAI_API_KEY="sua chave" -v "$(pwd)/workspace:/workspace" maria-agent
```

## Novidades da 0.0.4

1. Limpeza entre iteracoes do revisor e executor com Overwrite
2. Mais tools! execute_bash, pedir_confirmacao e edicao_precisa
3. Execucao via docker para dar mais liberdade ao agente
4. Interface visual aprimorada com rich
5. loop iterativo com comandos

## Comandos

### Todos os comandos começam com '/' (com excessao os de sair do agente)
1. '/historico' mostra o historico/contexto do agente
2. '/limpar' ou '/clear' limpa o historico/contexto do agente
3. '/ajuda' ou '/help' lista os comandos
4. 'sair', 'exit' ou 'quit' (sem barra) saiem do agente

Desenvolvido por soluty-321, espero que gostem!