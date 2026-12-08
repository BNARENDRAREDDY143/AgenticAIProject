from services.llm_service import generate

def run(context: str):
    return generate("Compare the supplied papers by objectives, problems, methods, algorithms, datasets, metrics, results, strengths, limitations, future scope. For each claim identify paper title and page marker. Do not compare unlike metrics as though equivalent. Use a Markdown table, then similarities, differences and overall synthesis.\n\n" + context)
