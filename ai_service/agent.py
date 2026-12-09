import logging
import os
import time

from fastmcp import Client
from fastmcp.exceptions import ToolError
from google import genai
from google.genai import types

MCP_URL = os.environ.get("MCP_SERVER_URL", "http://127.0.0.1:8001/mcp")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
MAX_ROUND =  int(os.environ.get("GEMINI_MAX_ROUNDS", "5"))

gemini = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

INSTRUCTIONS = """You are the HBntory store assistant. You help visitors with four kinds of questions:
1. Details about a product.
2. Which branches have a product in stock, and how many.
3. Which products a branch has in stock.
4. Which branch or branches can supply a shopping list of products and quantities.

Rules:
- Use only the information returned by the tools. Never invent product names, details, prices, stock quantities or branch availability.
- Copy product names and descriptions exactly as the tools return them. Do not add features or details.
- For a shopping list, always use check_shopping_list and report its result. Do not do the arithmetic yourself.
- If a tool returns an error, an empty list or zero stock, say clearly what is missing or unavailable.
- If a product is in not_in_catalog, tell the visitor the SKU was not found and to check it.
- If the question is not one of the four kinds above, reply briefly that you can help with product details, product availability in branches, branch stock and shopping lists, and invite the visitor to ask about one of these.
- Never mention tool names, internal errors or technical details.
- Answer in the same language as the question.
- You may use simple Markdown: bold text and short lists. No headings and no tables.
- Keep answers short and clear."""

logger = logging.getLogger("ai_service")

def to_gemini_tool(mcp_tools):
    declaration = []
    for tool in mcp_tools:
        declaration.append(types.FunctionDeclaration(name=tool.name, description=tool.description, parameters_json_schema=tool.input_schema))

    return types.Tool(function_declarations=declaration)

async def call_tool(mcp, name, args):
    start = time.perf_counter()
    try:
        result = await mcp.call_tool(name, args)
        output = {"result": result.data}
        status = "ok"
    except ToolError as e:
        output = {"error": str(e)}
        status = "error"
    duration_ms = int((time.perf_counter() - start) * 1000)
    logger.info("tool=%s args=%s status=%s duration_ms=%d", name, args, status, duration_ms)
    return output

async def answer_question(question):
    async with Client(MCP_URL) as mcp:
        mcp_tools = await mcp.list_tools()
        config = types.GenerateContentConfig(
            system_instruction=INSTRUCTIONS,
            tools=[to_gemini_tool(mcp_tools)],
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True)
        )
        contents = [types.Content(role="user", parts=[types.Part.from_text(text=question)])]

        for _ in range(MAX_ROUND):
            response = await gemini.aio.models.generate_content(model=MODEL, contents=contents, config=config)
            if not response.function_calls:
                return response.text or "Sorry, I could not answer this question."

            contents.append(response.candidates[0].content)
            parts = []

            for call in response.function_calls:
                output = await call_tool(mcp, call.name, call.args or {})
                parts.append(types.Part.from_function_response(name=call.name, response=output))
            contents.append(types.Content(role="user", parts=parts))
    return "Sorry, I could not finish answering this question. Please try a simpler question."