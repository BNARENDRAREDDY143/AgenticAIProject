from services.llm_service import generate

def run(context: str, mode: str = "detailed"):
    length = "about 150 words" if mode == "short" else "detailed, sectioned"
    return generate(f"Summarize the provided research-paper text as {length}. Cover title, objective, problem, motivation, methodology, algorithms, dataset, results, findings, limitations and future scope. For missing facts say 'Not specified in the paper'. Do not add unsupported claims.\n\n{context}")
