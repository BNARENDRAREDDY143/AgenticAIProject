from services.llm_service import generate

def run(context: str):
    return generate("Extract only evidence-supported research details. Return sections for methodology, framework, algorithms/models, dataset, evaluation metrics, experimental setup, results, limitations, and future scope. For absent details write 'Not specified in the paper'. Include page markers from the source text when present.\n\n" + context)
