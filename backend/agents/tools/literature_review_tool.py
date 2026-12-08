from services.llm_service import generate

def run(context: str, topic: str = ""):
    return generate(f"Draft an original, evidence-grounded literature review on {topic or 'the supplied papers'} with introduction, background, paper-wise related research, methods comparison, findings, limitations, opportunities, candidate research gap and conclusion. Cite only supplied paper titles and their actual available authors/years; label missing metadata. Do not invent citations or copy long passages.\n\n{context}")
