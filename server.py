import os
from mcp.server.fastmcp import FastMCP
from recovery import store, brief

mcp = FastMCP('CJDS Journey Recovery', host=os.getenv('HOST','127.0.0.1'), port=int(os.getenv('PORT','8000')))

@mcp.tool(description='Retrieve historical customer journey events and issue information for a verified customer ID.')
def get_customer_journey(customer_id: str) -> dict:
    """Retrieve customer journey history using the verified customer ID."""
    return brief(store(), customer_id)

@mcp.tool(description='Generate a consolidated customer recovery brief including repeat contacts, unresolved issues, missed commitments and recovery risk.')
def generate_recovery_brief(customer_id: str) -> dict:
    """Analyze historical customer interactions for recovery opportunities."""
    return brief(store(), customer_id)

@mcp.tool(description='Recommend a recovery action and routing priority based on the verified customer journey and calculated risk score.')
def recommend_recovery_action(customer_id: str) -> dict:
    """Return the recommended recovery action and routing priority."""
    b = brief(store(), customer_id)
    return {k:b[k] for k in ('score','route','recommendation','history_available')}

if __name__ == '__main__':
    if os.getenv('RENDER') or os.getenv('HOST') == '0.0.0.0':
        if os.getenv('MODE','demo') != 'demo':
            raise RuntimeError('Public deployment is restricted to fictional demo data')
    mcp.run(transport='streamable-http')
