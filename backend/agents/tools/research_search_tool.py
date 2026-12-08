"""Optional Crossref metadata lookup; results are labeled as external metadata."""
import httpx

async def run(query: str, limit: int = 5):
    async with httpx.AsyncClient(timeout=12) as client:
        response = await client.get("https://api.crossref.org/works", params={"query.title": query, "rows": limit})
        response.raise_for_status()
        items = response.json().get("message", {}).get("items", [])
    return [{"title": (item.get("title") or ["Not found"])[0],
             "authors": [" ".join(filter(None, [a.get("given"), a.get("family")])) for a in item.get("author", [])],
             "year": (item.get("published", {}).get("date-parts") or [["Not found"]])[0][0],
             "doi": item.get("DOI", "Not found"), "source": "Crossref"} for item in items]
