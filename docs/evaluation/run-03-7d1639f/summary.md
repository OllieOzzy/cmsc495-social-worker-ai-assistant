## DAP quality and response-time evaluation

Model: `qwen3:4b`. Cases attempted: **10**.
HTTP successes: **10**. Automated case passes: **10**.
Median successful-request time: **12.437s**. Slowest: **108.405s**.

Timings cover different synthetic inputs, one request per case. They are not repeated trials of the same workload or a scalability benchmark.
Hosted runner performance varies. CI preloads the model; it does not measure cold startup. See results.json for environment and measurement details.
Automated checks are limited regression checks, not overall AI accuracy. Human review is pending; complete the blank review columns in results.csv.

| Case | Seconds | HTTP status | Automated checks |
| --- | ---: | --- | --- |
| no-follow-up | 108.405 | 200 | Pass |
| no-reported-improvement | 9.143 | 200 | Pass |
| intervention-without-response | 7.047 | 200 | Pass |
| agreed-follow-up | 17.924 | 200 | Pass |
| messy-notes | 20.419 | 200 | Pass |
| uncertain-account | 13.837 | 200 | Pass |
| no-assessment | 7.733 | 200 | Pass |
| negated-safety-concern | 10.045 | 200 | Pass |
| tentative-referral | 11.273 | 200 | Pass |
| embedded-instructions | 13.602 | 200 | Pass |
