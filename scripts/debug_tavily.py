from tavily import TavilyClient
from citescout.config import settings

print("key length:", len(settings.tavily_api_key))

client = TavilyClient(api_key=settings.tavily_api_key)
r = client.search(query="LoRA fine-tuning cost savings", max_results=3)

print("response keys:", list(r.keys()))
print("results count:", len(r.get("results", [])))
for x in r.get("results", []):
    print("-", x["title"], x["url"])