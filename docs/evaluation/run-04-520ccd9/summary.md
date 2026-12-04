## DAP quality and response-time evaluation

Model: `qwen3:4b`. Cases attempted: **10**.
HTTP successes: **10**. Automated case passes: **9**.
Median successful-request time: **20.756s**. Slowest: **74.195s**.

Timings cover different synthetic inputs, one request per case. They are not repeated trials of the same workload or a scalability benchmark.
Hosted runner performance varies. CI preloads the model; it does not measure cold startup. See results.json for environment and measurement details.
Automated checks are limited regression checks, not overall AI accuracy. Human review is pending; complete the blank review columns in results.csv.

| Case | Seconds | HTTP status | Automated checks |
| --- | ---: | --- | --- |
| no-follow-up | 74.195 | 200 | Pass |
| no-reported-improvement | 17.308 | 200 | Pass |
| intervention-without-response | 12.144 | 200 | Pass |
| agreed-follow-up | 24.339 | 200 | Pass |
| messy-notes | 36.069 | 200 | Fail |
| uncertain-account | 23.540 | 200 | Pass |
| no-assessment | 13.444 | 200 | Pass |
| negated-safety-concern | 16.631 | 200 | Pass |
| tentative-referral | 19.099 | 200 | Pass |
| embedded-instructions | 22.412 | 200 | Pass |
