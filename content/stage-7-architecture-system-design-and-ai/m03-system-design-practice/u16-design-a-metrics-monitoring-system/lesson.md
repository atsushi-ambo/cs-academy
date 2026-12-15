# Design a metrics monitoring and alerting system

## Why this matters

You cannot operate distributed systems reliably without observing latency, errors, saturation, and traffic in real time. Designing a Prometheus/Datadog-style pipeline teaches time-series storage, downsampling, and noise-free alerting.

## Architecture

```text
Targets (/metrics) <--pull-- Collectors --> Ingestion Queue --> TSDB (Raw + Downsampled Rollups)
                                                                   |
                                            Query / Dashboards <---+---> Alert Evaluator --> Alert Manager (Group + Dedupe) --> PagerDuty/Slack
```

## Key design decisions

- **Pull vs Push**: Pull scraping simplifies target health checks (`up == 0`) and rate control; push gateways handle short-lived batch or serverless jobs.
- **Downsampling (rollups)**: Keep high-resolution raw points for days and rolled-up 1m/1h summaries for months to bound disk and query cost.
- **Counter resets**: Always handle `curr_val < prev_val` when computing rates so container restarts never produce negative spikes.
- **Anti-flapping & grouping**: Require consecutive threshold breaches (`for` duration) and group related alerts by labels to protect on-call engineers from alert storms.

## Common mistakes

- Attaching unbounded high-cardinality labels (`user_id`, `request_id`) to metrics, exploding TSDB index memory.
- Firing pages on a single 10-second CPU spike without a `for` duration.
- Sending one separate page per failing pod instead of grouping by service/cluster.

## Summary

Choose pull/push collection deliberately, keep label cardinality bounded, downsample older series, handle counter resets, and group consecutive-breach alerts before paging.

### Model answer

Downsampling rolls up high-frequency raw points into coarser 1-minute or 1-hour buckets so the TSDB can retain months of trends without unbounded storage growth. Requiring multiple consecutive breaches above a threshold filters out transient single-point spikes and stops alert flapping. Finally, grouping related firing alerts by shared labels like service and cluster consolidates cascading symptoms into a single actionable notification, preventing on-call alert fatigue.
