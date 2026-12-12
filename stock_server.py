"""MCP server exposing Campus Mart stock and prices.

Run independently with: python stock_server.py
The agent starts this server automatically through MCPAdapter.
"""
from fastmcp import FastMCP

mcp = FastMCP("campus-mart-stock-server")

# Product -> size, quantity on shelf, price in Pakistani rupees.
STOCK = {
    "milk": {"size": "1 litre", "qty": 24, "price": 280},
    "rice": {"size": "5 kg", "qty": 0, "price": 1650},
    "eggs": {"size": "1 dozen", "qty": 40, "price": 420},
    "cooking oil": {"size": "1 litre", "qty": 15, "price": 610},
    "bread": {"size": "large loaf", "qty": 30, "price": 180},
    "tea": {"size": "500 g", "qty": 8, "price": 950},
}


@mcp.tool
def check_stock(item: str) -> dict:
    """Check whether a Campus Mart product is in stock and get its price.

    Call this tool whenever the customer asks about stock, availability,
    quantity, or price. Pass a product name such as "rice" or "cooking oil".
    """
    query = item.lower().strip()
    for name, info in STOCK.items():
        if name in query:
            quantity = info["qty"]
            return {
                "item": name,
                "size": info["size"],
                "in_stock": quantity > 0,
                "quantity": quantity,
                "price_rs": info["price"],
            }
    return {"error": "item not found", "available_items": list(STOCK)}


if __name__ == "__main__":
    mcp.run()
