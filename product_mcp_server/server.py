import os
from dotenv import load_dotenv
from fastmcp import FastMCP

load_dotenv()

from products import get_product_details, list_products
from shopping import check_shopping_list
from stock import get_stock_by_branch, get_stock_by_product, list_branches


mcp = FastMCP("hbntory")

for tool in [get_product_details, list_products, list_branches, get_stock_by_product, get_stock_by_branch, check_shopping_list]:
    mcp.tool(tool)

                        
if __name__ == "__main__":
    mcp.run(transport="http", host=os.environ.get("MCP_HOST", "127.0.0.1"), port=8001)
