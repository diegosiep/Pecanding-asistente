import asyncio

import pytest

from mistralai import agents

import main

CSV = """order_id,client,city,amount,status
1,Ana,Mexico City,380,paid
2,Luis,Guadalajara,120,pending
3,Ana,Mexico City,250,paid
4,Maria,Monterrey,90,refunded
5,Luis,Guadalajara,410,paid
"""


def make_ctx(session_id: str = "s-test") -> agents.ToolCallbackContext:
    return agents.ToolCallbackContext(agents.CallbackSession(id=session_id, turn_id="t-1"), tool_call_id="c-1")


def test_load_and_describe() -> None:
    res = main.load_csv(make_ctx(), CSV, "orders")
    assert res["rows"] == 5
    assert res["columns"] == 5
    assert res["column_names"] == ["order_id", "client", "city", "amount", "status"]
    desc = {d["column"]: d for d in main.describe_columns(make_ctx())}
    assert desc["amount"]["min"] == 90
    assert desc["amount"]["max"] == 410
    assert desc["city"]["unique"] == 3
    assert desc["status"]["top_values"]["paid"] == 3


def test_filter_rows() -> None:
    main.load_csv(make_ctx(), CSV, "orders")
    assert main.filter_rows(make_ctx(), "city", "==", "Guadalajara")["matched_rows"] == 2
    assert main.filter_rows(make_ctx(), "amount", ">", 300)["matched_rows"] == 2
    assert main.filter_rows(make_ctx(), "status", "isin", ["paid", "pending"])["matched_rows"] == 4
    contains = main.filter_rows(make_ctx(), "city", "contains", "mex")
    assert contains["matched_rows"] == 2
    assert contains["rows"][0]["client"] == "Ana"


def test_group_by_aggregate() -> None:
    main.load_csv(make_ctx(), CSV, "orders")
    res = main.group_by_aggregate(
        make_ctx(),
        ["city"],
        [{"column": "amount", "agg": "sum"}, {"column": "order_id", "agg": "count"}, {"column": "*", "agg": "count"}],
    )
    rows = {r["city"]: r for r in res["rows"]}
    assert rows["Mexico City"]["amount_sum"] == 630
    assert rows["Guadalajara"]["order_id_count"] == 2
    assert rows["Monterrey"]["*_count"] == 1
    by_status = main.group_by_aggregate(make_ctx(), ["status"], [{"column": "amount", "agg": "mean"}])
    amounts = {r["status"]: r["amount_mean"] for r in by_status["rows"]}
    assert amounts["paid"] == pytest.approx((380 + 250 + 410) / 3)


def test_tool_errors() -> None:
    with pytest.raises(agents.ToolError):
        main.describe_columns(make_ctx("no-dataset"))
    main.load_csv(make_ctx(), CSV, "orders")
    with pytest.raises(agents.ToolError):
        main.filter_rows(make_ctx(), "nope", "==", "x")
    with pytest.raises(agents.ToolError):
        main.group_by_aggregate(make_ctx(), ["city"], [{"column": "amount", "agg": "wat"}])
    with pytest.raises(agents.ToolError):
        main.load_csv(make_ctx("big"), "a,b\n" + "1,2\n" * 300000, "big")


def test_scripted_model_run() -> None:
    async def run() -> agents.Completed | object:
        test_agent = agents.Agent(
            model="mistral-small-latest",
            name="csv-data-analyst-test",
            instructions="test",
            tools=[main.load_csv, main.describe_columns, main.filter_rows, main.group_by_aggregate],
        )
        test_agent = test_agent.override(
            model=agents.testing.ScriptedModel(
                [
                    agents.testing.call("load_csv", csv_text=CSV, source_name="orders"),
                    agents.testing.call("describe_columns"),
                    agents.testing.call("filter_rows", column="status", operator="==", value="paid"),
                    agents.testing.call(
                        "group_by_aggregate",
                        group_by=["city"],
                        aggregations=[{"column": "amount", "agg": "sum"}],
                    ),
                    agents.testing.reply("done"),
                ]
            )
        )
        async with agents.local_runtime():
            return await test_agent.run("load the file and aggregate")

    state = asyncio.run(run())
    assert isinstance(state, agents.Completed), state
    assert state.text == "done"
    assert [c.name for c in state.tool_calls] == [
        "client.load_csv",
        "client.describe_columns",
        "client.filter_rows",
        "client.group_by_aggregate",
    ]


def test_agent_definition() -> None:
    assert main.agent is not None


def test_provider_switch(monkeypatch: pytest.MonkeyPatch) -> None:
    assert main._build_completion("mistral-small-latest") is None
    monkeypatch.setenv("AGENT_PROVIDER", "ollama")
    cfg = main._build_completion("qwen3:4b")
    assert cfg is not None and cfg.type == "ollama" and cfg.model == "qwen3:4b"
    monkeypatch.setenv("AGENT_PROVIDER", "openai-compat")
    monkeypatch.setenv("AGENT_API_BASE", "http://localhost:8000/v1")
    cfg = main._build_completion("qwen3:4b")
    assert cfg is not None and cfg.type == "openai" and cfg.base_url == "http://localhost:8000/v1"
