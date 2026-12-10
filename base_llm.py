from langchain_openai import ChatOpenAI

llm = ChatOpenAI(
    model="gpt-6-luna",
    use_responses_api=True,
    reasoning_effort="low"
)

llm_planner = ChatOpenAI(
    model="gpt-6.2-sol",
    use_responses_api=True,
    reasoning_effort="medium"
)

llm_executor = ChatOpenAI(
    model="gpt-6-luna",
    use_responses_api=True,
    reasoning_effort="low"
)

llm_revis = ChatOpenAI(
    model="gpt-6.1-terra",
    use_responses_api=True,
    reasoning_effort="low"
)