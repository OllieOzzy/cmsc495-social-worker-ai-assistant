## DAP quality and response-time evaluation

Model: `qwen3:4b`. Cases attempted: **10**.
HTTP successes: **10**. Automated case passes: **10**.
Median successful-request time: **21.503s**. Slowest: **77.589s**.

Timings cover different synthetic inputs, one request per case. They are not repeated trials of the same workload or a scalability benchmark.
Hosted runner performance varies. CI preloads the model; it does not measure cold startup. See results.json for environment and measurement details.
Automated checks are limited regression checks, not overall AI accuracy. Human review is pending; complete the blank review columns in results.csv.

| Case | Seconds | HTTP status | Automated checks |
| --- | ---: | --- | --- |
| no-follow-up | 77.589 | 200 | Pass |
| no-reported-improvement | 17.922 | 200 | Pass |
| intervention-without-response | 12.577 | 200 | Pass |
| agreed-follow-up | 24.807 | 200 | Pass |
| messy-notes | 37.518 | 200 | Pass |
| uncertain-account | 24.418 | 200 | Pass |
| no-assessment | 13.845 | 200 | Pass |
| negated-safety-concern | 17.236 | 200 | Pass |
| tentative-referral | 20.021 | 200 | Pass |
| embedded-instructions | 22.985 | 200 | Pass |
