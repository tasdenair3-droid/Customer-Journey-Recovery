# CJDS Journey Recovery V1
Local PoC; fictional data only. Python 3.10+. No external CRM or AI. SQLite is only a mock CJDS adapter, not a production customer repository.

## Run
Extract ZIP, open terminal in folder. `python cli.py seed`, `python dashboard.py`, open http://127.0.0.1:8081. Agent/supervisor share a read-only journey view. Customer 3003001 has three previous calls and two confirmed missed appointments. `python cli.py brief` shows routing recommendation. In another terminal run `python cli.py outcome --issue OUTAGE1 --status PLAN_CREATED --evidence "Priority visit proposed"`; refresh. To simulate verified restoration use `--status VERIFIED_RESOLVED --evidence "Customer confirmed service restored"`. No actual fulfillment or retention verification occurs.

Optional MCP: `python -m pip install -r requirements.txt`, `python server.py`. Local endpoint http://127.0.0.1:8000/mcp. Three read-only tools. No native desktop embedding. Never expose unauthenticated services.

## Cisco integration boundary
Live adapter mode is a contract, NOT a completed Cisco API connector. Set MODE=adapter, CJDS_ADAPTER_URL and CJDS_ADAPTER_TOKEN only after implementing an authenticated tenant-specific mapping service. It accepts POST JSON operation get_events/customer_id or put_event/event and returns {"events":[...]} or ingestion acknowledgement. Map the normalized event format to actual CJDS APIs; verify pagination, identity, idempotency, retention, scopes and region. No fallback to mock in adapter mode. CLI supports adapter mode; dashboard is demo-only. MCP is local-only and must not be used with real data until authorization is implemented.

## Flow setup
Enable AI Assistant post-call summaries and configure template. On eligible PhoneContactEnded, retrieve summary after wrap-up using tenant-supported Summaries API. Retry boundedly if not ready; do not fabricate missing summary. Map response to normalized fields and verified customer ID, stable issue ID, interaction ID and original timestamp. `python cli.py ingest --customer 3003001 --file sample_summary.json` demonstrates ingestion. Production needs an authenticated ingestion endpoint or scheduled worker; neither is included. Use interaction ID for deduplication; revised summaries require an explicit versioning policy. Use CJDS as source of truth. Before routing, call authorized recovery endpoint (not implemented) and map recommendation to configured queues; fallback to standard routing on errors. ANI alone is not authentication. Do not store payment details or sensitive identifiers in summaries. Missing commitment evidence is not a confirmed breach. Issue IDs must be assigned by trusted workflow, not guessed from free text. Risk rules are illustrative, not trained predictions.

References to validate: https://developer.webex.com/webex-contact-center/docs/journey-getting-started ; https://developer.webex.com/webex-contact-center/docs/api/v1/data-ingestion ; https://help.webex.com/en-us/article/ndt475w/
