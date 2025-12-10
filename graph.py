from langgraph.graph import StateGraph, END
from typing import TypedDict, Optional, List, Any

# Import your agent functions
from agents.schema_fetch import fetch_schema_for_query
from agents.llm_sql import nl_to_sql
from agents.oracle_tools import execute_sql
from agents.summarize import summarize

# ✅ Define state schema
class State(TypedDict):
    query: str
    schema: Optional[str]
    sql: Optional[str]
    result: Optional[List[Any]]
    summary: Optional[str]


def build_graph():
    # ✅ State Schema must be passed here
    graph = StateGraph(State)

    graph.add_node("fetch_schema", lambda s: {
        "schema": fetch_schema_for_query(s["query"])[1]
    })

    graph.add_node("gen_sql", lambda s: {
        "sql": nl_to_sql(s["query"], s["schema"])
    })

    graph.add_node("execute", lambda s: {
        "result": execute_sql(s["sql"])
    })

    graph.add_node("summ", lambda s: {
        "summary": summarize(s["query"], s["result"][1])
    })

    # Flow
    graph.set_entry_point("fetch_schema")
    graph.add_edge("fetch_schema", "gen_sql")
    graph.add_edge("gen_sql", "execute")
    graph.add_edge("execute", "summ")
    graph.add_edge("summ", END)

    return graph.compile()
