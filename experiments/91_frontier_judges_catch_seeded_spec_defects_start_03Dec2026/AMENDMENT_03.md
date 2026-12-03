# 12-03-2026 AMENDMENT_03: preserve rejected CLI event evidence

As of 12-03-2026 10:31 PST, after bank freeze f291beda. No accepted judge forecast yet. Opus and Carbon probes returned quota errors. Initial Astra invocations returned text and usage, but the harness rejected an item.completed event type as tool use; its type and response were not retained by the exception handler. These exhausted attempts stay missing and their usage/error records are preserved. Do not rerun an item beyond two attempts.

Before another call, make the invocation exception carry raw response, metadata, rejected event type and transcript into the durable forecast record. This is a transport-observability fix, with no prompt, label, item, model, threshold or scoring change. Probe Astra M1 identity once to diagnose the event while retaining the same scientific prompt. Actual external tool calls remain disallowed for validity. Any parser adjustment will be recorded here before further scoring.
