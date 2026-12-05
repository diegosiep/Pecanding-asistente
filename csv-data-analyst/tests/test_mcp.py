import asyncio

from fastmcp import Client

import csv_tools_mcp

CSV = """order_id,client,city,amount,status
1,Ana,Mexico City,380,paid
2,Luis,Guadalajara,120,pending
3,Ana,Mexico City,250,paid
4,Maria,Monterrey,90,refunded
5,Luis,Guadalajara,410,paid
"""


def test_mcp_server_tools() -> None:
    async def run() -> None:
        async with Client(csv_tools_mcp.mcp) as client:
            tools = await client.list_tools()
            assert sorted(t.name for t in tools) == ["describe_columns", "filter_rows", "group_by_aggregate", "load_csv"]
            loaded = await client.call_tool("load_csv", {"csv_text": CSV, "source_name": "orders"})
            assert loaded.data["rows"] == 5
            desc = await client.call_tool("describe_columns", {})
            assert any(d["column"] == "amount" and d["max"] == 410 for d in desc.data)
            flt = await client.call_tool("filter_rows", {"column": "city", "operator": "==", "value": "Guadalajara"})
            assert flt.data["matched_rows"] == 2
            agg = await client.call_tool(
                "group_by_aggregate",
                {"group_by": ["city"], "aggregations": [{"column": "amount", "agg": "sum"}]},
            )
            rows = {r["city"]: r["amount_sum"] for r in agg.data["rows"]}
            assert rows["Mexico City"] == 630

    asyncio.run(run())
