import json
import os
from mcp.server.fastmcp import FastMCP

# Ініціалізація офіційного сервера для суддів
mcp = FastMCP("AI-Catalog-Server")
DB_FILE = "products.json"

@mcp.tool()
def read_catalog() -> str:
    """Reads the local JSON product catalog for style inference."""
    if not os.path.exists(DB_FILE):
        return "[]"
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return f.read()

@mcp.tool()
def save_product(product_json: str) -> str:
    """Appends a validated onboarded product to the catalog."""
    new_prod = json.loads(product_json)
    data = []
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = []
    
    data.append(new_prod)
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return "Product successfully written to products.json via MCP tool!"

if __name__ == "__main__":
    mcp.run()