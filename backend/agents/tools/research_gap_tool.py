from services.llm_service import generate

def run(context: str):
    return generate("From the supplied evidence, propose candidate research gaps only. For each give title, description, supporting papers and page evidence, limitations/future directions, possible research direction, and a research question. Do not claim novelty or that a gap is unexplored. If evidence is insufficient, say so.\n\n" + context)
