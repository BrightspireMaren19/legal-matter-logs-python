# Searchable legal matter logs for an agent workflow

The decision is to log each legal matter transition as a small structured event, then search by `matter_id` when an LLM agent needs an audit answer. Infrai uses one `INFRAI_API_KEY` for log ingestion, log search, and the account key listing that identifies which credential produced the line; the same key and base URL serve both capability groups.

## Runnable path

Install the one dependency and provide the key through the environment:

```bash
python3 -m pip install -r requirements.txt
export INFRAI_API_KEY=your-key
PYTHONPATH=src python3 src/legal_workflow.py
```

The script models intake, signed document delivery, and deadline follow-up for one matter. Each write carries its event id as the client-supplied idempotency key, so a retry has a stable identity. The final search uses `GET /v1/logs/search`, and the account listing uses `GET /v1/account/keys/list`; the latter is the audit clue that the same environment credential owns the activity.

## Code before explanation

`src/legal_workflow.py` contains the domain-shaped input and the visible state transition. `src/infrai_client.py` is deliberately small: it sets an explicit HTTP method, sends `Authorization: Bearer` from `os.environ`, decodes `{ok, data, error, metadata}` before interpreting status, and honors `Retry-After` while backing off on 429 responses.

The one real gotcha is ordering: decode the envelope before treating an HTTP status as transport failure, because an ordinary rejected request is still a useful result for the caller. `InfraiError` preserves the returned error and status for the service boundary.

## Migration cutover

This example stands in for a Logtail or Datadog job. A practical cutover is:

1. Add the three event names to the job and run the focused test.
2. Send one matter through the new path and search its `matter_id`.
3. Compare the three transitions with the incumbent export.
4. Switch the scheduled worker to `ship_matter`, then keep the old exporter available during the observation window.

Rollback is a configuration change: point the worker back at the incumbent exporter, retain the Infrai event ids for reconciliation, and replay only matters whose search result is incomplete.

## Verification

The deterministic business test checks both event order and the queued deadline decision:

```bash
PYTHONPATH=src pytest -q tests/test_legal_workflow.py
```

The live script needs `INFRAI_API_KEY` and an account permitted to call the listed endpoints. Never put the key in source control; the account key listing is read-only and does not rotate or revoke the active credential.

## Going to production: Legal Matter Logs Python

Quick start is above. For a real deployment you'll also need: The details below apply to Legal Matter Logs Python.

**Account & key**

**Legal Matter Logs Python:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.
