
tools = {
    "query_sales": "READ",
    "search_kb": "READ",
    "fetch_api_data": "READ",
    "draft_email": "WRITE",
    "send_email": "SEND_DELETE",
    "update_crm": "WRITE",
    "delete_record": "SEND_DELETE",
    "generate_report": "WRITE"
}


def execute_tool(tool, approved=False):

    if tool not in tools:
        return "Unknown tool"

    risk = tools[tool]

    if risk == "READ":
        return "Tool executed automatically"

    elif risk == "WRITE":
        return "Tool executed and user notified"

    elif risk == "SEND_DELETE":

        if not approved:
            return "BLOCKED: Human approval required"

        return "Sensitive action executed after approval"


print("TOOL CLASSIFICATION")

for tool, risk in tools.items():
    print(tool, "->", risk)


print("\nTEST 1: READ")

print(execute_tool("query_sales"))


print("\nTEST 2: WRITE")

print(execute_tool("draft_email"))


print("\nTEST 3: SEND WITHOUT APPROVAL")

print(execute_tool("send_email"))


print("\nTEST 4: SEND WITH APPROVAL")

print(execute_tool("send_email", approved=True))


print("\nTEST 5: DELETE WITHOUT APPROVAL")

print(execute_tool("delete_record"))
