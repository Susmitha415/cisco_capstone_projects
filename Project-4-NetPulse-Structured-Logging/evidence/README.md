# Project 4 Evidence

- `01-swagger-endpoints.png`: existing NetPulse Swagger routes.
- `register-headers.txt` and `register-response.json`: registration response with `X-Request-ID: lab-trace-401`.
- `patch-headers.txt` and `patch-response.json`: offline PATCH response with the same request ID.
- `trace-lab-401.jsonl`: JSON events correlated with `lab-trace-401`.
- `alerts-after-trace.json`: exactly one offline alert for RTR-401 after repeated PATCH.
- `summary-after-trace.json`: one offline device and sorted device types.
- `pytest-output.txt`: 19 passing tests, including redaction and tracing tests.

The live workflow used RTR-401 and `lab-trace-401`. One offline alert was created; the repeated offline PATCH produced no duplicate alert. The fake-token redaction test verifies `DEMO-DO-NOT-USE` is masked and `RTR-TEST` remains visible.
