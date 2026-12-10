import os
from mcp.server.fastmcp import FastMCP
from recovery import store,brief,ingest,outcome
mcp=FastMCP('CJDS Journey Recovery',host=os.getenv('HOST','127.0.0.1'),port=int(os.getenv('PORT','8000')))
@mcp.tool()
def get_customer_journey(customer_id:str)->dict:return brief(store(),customer_id)
@mcp.tool()
def generate_recovery_brief(customer_id:str)->dict:return brief(store(),customer_id)
@mcp.tool()
def recommend_recovery_action(customer_id:str)->dict:
 b=brief(store(),customer_id);return {k:b[k] for k in ('score','route','recommendation','history_available')}
if __name__=='__main__':
 if os.getenv('RENDER') or os.getenv('HOST')=='0.0.0.0':
  if os.getenv('MODE','demo')!='demo': raise RuntimeError('Public deployment is restricted to fictional demo data')
 mcp.run(transport='streamable-http')
