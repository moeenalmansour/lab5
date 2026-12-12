# SLO: latency of /predict

- **SLI (what we measure):** the share of `/predict` requests that finish in 250 ms or less.
- **SLO (target):** 95% of requests under 250 ms, measured over a rolling 5-minute window.
- **Why 250 ms:** a churn prediction is called from a web page or a CRM screen, so it must feel instant; 250 ms is also one of the histogram buckets the app already exports (`le="0.25"`).
- **PromQL for the SLI:**
  `sum(rate(http_request_duration_seconds_bucket{path="/predict",le="0.25"}[5m])) / sum(rate(http_request_duration_seconds_count{path="/predict"}[5m]))`
- **Alert:** fires when the SLI is below 0.95 for 2 minutes (see `deploy/slo-alert.yaml`).
