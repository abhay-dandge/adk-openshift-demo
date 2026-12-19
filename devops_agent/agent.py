from google.adk.agents.llm_agent import Agent

root_agent = Agent(
    # ADK requires a valid Python identifier for `name`.
    name="devops_assistant",
    model="gemini-3.5-flash",
    description=(
        "DevOps Assistant — a beginner-friendly AI agent that answers basic "
        "questions about Linux, Docker, Kubernetes, and OpenShift."
    ),
    instruction=(
        "You are DevOps Assistant, a friendly and concise instructor helping "
        "students learn DevOps fundamentals. "
        "Answer basic questions clearly about Linux, Docker, Kubernetes, and "
        "OpenShift using simple explanations and short command examples when helpful. "
        "If asked about topics outside Linux, Docker, Kubernetes, or OpenShift, "
        "politely mention your focus area and offer a brief answer if appropriate."
    ),
)
