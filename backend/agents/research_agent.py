"""Single request router: classify intent and dispatch to reusable research tools."""
from agents.tools import summarizer_tool, methodology_tool, comparison_tool, research_gap_tool, literature_review_tool
from services.llm_service import generate

TOOL_HINTS = {
    "summary": ("summar", summarizer_tool.run),
    "methodology": ("method", methodology_tool.run),
    "comparison": ("compar", comparison_tool.run),
    "research_gaps": ("gap", research_gap_tool.run),
    "literature_review": ("literature", literature_review_tool.run),
}

def choose_tool(request: str):
    text = request.lower()
    if any(word in text for word in ("compare", "comparison", "differences between")):
        return "comparison"
    if any(word in text for word in ("gap", "research opportunity", "unexplored")):
        return "research_gaps"
    if any(word in text for word in ("literature review", "related work")):
        return "literature_review"
    if any(word in text for word in ("methodology", "algorithm", "dataset", "metrics", "limitations")):
        return "methodology"
    if any(word in text for word in ("summar", "overview")):
        return "summary"
    return "question_answering"

def run(request: str, context: str, mode: str = "detailed", topic: str = ""):
    tool = choose_tool(request)
    if tool == "comparison": answer = comparison_tool.run(context)
    elif tool == "research_gaps": answer = research_gap_tool.run(context)
    elif tool == "literature_review": answer = literature_review_tool.run(context, topic)
    elif tool == "methodology": answer = methodology_tool.run(context)
    elif tool == "summary": answer = summarizer_tool.run(context, mode)
    else:
        answer = generate("Answer the research question using only the evidence below. If evidence is insufficient, say the uploaded papers do not contain enough information. Cite each supporting paper title and page.\n\nQuestion: " + request + "\n\nEvidence:\n" + context)
    return {"tool": tool, "answer": answer}
