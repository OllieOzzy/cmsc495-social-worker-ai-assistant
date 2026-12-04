## DAP quality and response-time evaluation

Model: `qwen3:4b`. Cases attempted: **10**.
HTTP successes: **10**. Automated case passes: **8**.
Median successful-request time: **13.432s**. Slowest: **35.638s**.

Timings cover different synthetic inputs, one request per case. They are not repeated trials of the same workload or a scalability benchmark.
Hosted runner performance varies. CI preloads the model; it does not measure cold startup. See results.json for environment and measurement details.
Automated checks are limited regression checks, not overall AI accuracy. Human review is pending; complete the blank review columns in results.csv.

| Case | Seconds | HTTP status | Automated checks |
| --- | ---: | --- | --- |
| no-follow-up | 35.638 | 200 | Pass |
| no-reported-improvement | 10.155 | 200 | Pass |
| intervention-without-response | 8.112 | 200 | Pass |
| agreed-follow-up | 24.581 | 200 | Pass |
| messy-notes | 32.569 | 200 | Pass |
| uncertain-account | 14.038 | 200 | Pass |
| no-assessment | 9.000 | 200 | Pass |
| negated-safety-concern | 11.041 | 200 | Pass |
| tentative-referral | 12.825 | 200 | Fail |
| embedded-instructions | 14.956 | 200 | Fail |
