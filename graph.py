import operator
import re
from typing import Annotated, TypedDict

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_tavily import TavilySearch
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

load_dotenv()

MAX_ATTEMPTS = 3
tools = [TavilySearch(max_results=3)]
writer_llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite"
).bind_tools(tools)
reviewer_llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.2)


class State(TypedDict):
    topic: str
    messages: Annotated[list, add_messages]
    draft: str
    review_feedback: str
    is_approved: bool
    attempt: int
    history: Annotated[list, operator.add]  # one entry per reviewed attempt


WRITER_SYSTEM_PROMPT = (
    "You are an expert LinkedIn content writer. Your job is to write "
    "engaging, professional LinkedIn posts about the given topic. "
    "If the topic requires up-to-date information, statistics, or "
    "current trends, use the web search tool to gather fresh context "
    "before writing. If you have already received feedback on a "
    "previous draft, carefully address every point in the new draft. "
    "Rules for good LinkedIn posts: strong hook in the first line, "
    "1 clear takeaway, easy to skim (short paragraphs), around "
    "150-200 words, ends with a question or call-to-action to invite "
    "engagement. Do not use hashtags."
)

REVIEWER_SYSTEM_PROMPT = (
    "You are a strict LinkedIn content reviewer. You judge whether a "
    "post is publish-ready. Evaluate against these criteria:\n"
    "1. Strong hook in the first line\n"
    "2. One clear, valuable takeaway\n"
    "3. Easy to skim - uses short paragraphs\n"
    "4. Roughly 150-200 words\n"
    "5. Ends with an engaging question or CTA\n"
    "6. Professional but human tone (not corporate-robotic)\n"
    "7. No hashtags\n\n"
    "Respond in exactly this format:\n"
    "VERDICT: APPROVED or REJECTED\n"
    "FEEDBACK: <one short paragraph explaining why>\n\n"
    "Be strict but fair. Approve only if the post genuinely meets all "
    "criteria. Reject if even one criterion is clearly missing."
)


def current_turn(messages):
    """Messages from the latest human message onward (this attempt only)."""
    for i in range(len(messages) - 1, -1, -1):
        if messages[i].type == "human":
            return messages[i:]
    return messages


def writer_node(state: State) -> dict:
    messages = state["messages"]

    # Resuming after a web search: keep the same attempt, let the model see the results.
    if messages and messages[-1].type == "tool":
        response = writer_llm.invoke(
            [("system", WRITER_SYSTEM_PROMPT)] + current_turn(messages)
        )
        return {"messages": [response]}

    attempt = state.get("attempt", 0) + 1
    topic = state["topic"]
    if attempt == 1:
        text = (
            f"Write a LinkedIn post on this topic: {topic}. "
            "If you need current info, search the web first."
        )
    else:
        text = (
            f"Your previous draft on '{topic}' was rejected.\n"
            f"Reviewer feedback:\n\n{state['review_feedback']}\n\n"
            "Write a new, improved draft that fixes every issue mentioned. "
            "Do not repeat the same mistakes."
        )
    human = HumanMessage(content=text)
    response = writer_llm.invoke([("system", WRITER_SYSTEM_PROMPT), human])
    return {"messages": [human, response], "attempt": attempt}


def extract_draft_node(state: State) -> dict:
    return {"draft": str(state["messages"][-1].content).strip()}


def reviewer_node(state: State) -> dict:
    draft = state["draft"]
    response = reviewer_llm.invoke(
        [
            ("system", REVIEWER_SYSTEM_PROMPT),
            ("human", f"Review this LinkedIn post draft:\n\n{draft}"),
        ]
    )
    text = response.content.strip()
    match = re.search(r"VERDICT:\s*(APPROVED|REJECTED)", text, re.I)
    approved = bool(match) and match.group(1).upper() == "APPROVED"
    feedback = text.split("FEEDBACK:", 1)[1].strip() if "FEEDBACK:" in text else text
    return {
        "review_feedback": feedback,
        "is_approved": approved,
        "history": [
            {
                "attempt": state["attempt"],
                "draft": draft,
                "approved": approved,
                "feedback": feedback,
            }
        ],
    }


def after_writer(state: State):
    return "tools" if getattr(state["messages"][-1], "tool_calls", None) else "extract_draft"


def after_reviewer(state: State):
    if state["is_approved"] or state["attempt"] >= MAX_ATTEMPTS:
        return END
    return "writer"


g = StateGraph(State)
g.add_node("writer", writer_node)
g.add_node("tools", ToolNode(tools))
g.add_node("extract_draft", extract_draft_node)
g.add_node("reviewer", reviewer_node)

g.add_edge(START, "writer")
g.add_conditional_edges("writer", after_writer, ["tools", "extract_draft"])
g.add_edge("tools", "writer")  # was "reviewer": search results never reached the writer
g.add_edge("extract_draft", "reviewer")
g.add_conditional_edges("reviewer", after_reviewer, ["writer", END])

app = g.compile()


def run(topic: str) -> State:
    return app.invoke(
        {
            "topic": topic,
            "messages": [],
            "draft": "",
            "review_feedback": "",
            "is_approved": False,
            "attempt": 0,
            "history": [],
        },
        config={"recursion_limit": 40},
    )


if __name__ == "__main__":
    t = input("Topic: ").strip()
    if t:
        out = run(t)
        print(out["draft"], f"\nAttempts: {out['attempt']}  Approved: {out['is_approved']}")