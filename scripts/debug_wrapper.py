from citescout.tools.search import web_search

short = "LoRA fine-tuning cost savings"
long = "How does LoRA reduce trainable parameters and VRAM requirements?"

print("short ->", len(web_search(short)))
print("long  ->", len(web_search(long)))