import re

def run(text: str):
    """Conservative extraction: retain reference lines and never infer missing metadata."""
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    start = next((i for i, line in enumerate(lines) if re.match(r"^(?:\d+(?:\.\d+)?\s+)?(references|bibliography)\s*$", line, re.I)), None)
    if start is None:
        return []
    entries = []
    for line in lines[start + 1:]:
        if re.match(r"^(appendix|acknowledg(e)?ments?)\b", line, re.I):
            break
        if len(line) > 25 and (re.match(r"^\s*\[\d+\]", line) or re.match(r"^\s*\d+[.)]\s", line) or re.search(r"\b(?:19|20)\d{2}\b", line) or "doi.org/" in line.lower() or "10." in line):
            doi = re.search(r"10\.\d{4,9}/[-._;()/:A-Z0-9]+", line, re.I)
            year = re.search(r"\b(?:19|20)\d{2}\b", line)
            entries.append({"raw": line, "doi": doi.group(0).rstrip(".,;") if doi else "Not found", "year": year.group(0) if year else "Not found"})
    return entries
