# Long-running jobs


Long jobs (simulations, clusters, batch analyses, anything that runs for more than a few minutes on a remote host) produce the most expensive prompts in the corpus: "keep trying", "keep working on it", "are we done?" each cost 60 to 160 tool calls because the first prompt had no finish line. When the request hands off a long job, use this variant of the template. The extra lines are the ones that stop the nudging.

```
Goal: <what is running and where it writes>

Why: <one sentence>

Context:
- <host, queue, input paths, script or command>
- <dependencies: what must finish before this starts>

Stages (if more than one, e.g. strip -> merge -> cluster -> analyses):
1. <stage> -- check: <file/exit code that proves it finished>
2. <stage> -- starts only after check 1 passes

Done when:
- <the output file exists and passes this check>
- <the job state shows completed, not just submitted>

If it fails:
- Retry at most <N> times for transient errors (node failure, timeout). Stop and report for anything else.
- Use the authorized host and resources; ask before a material change that the user has not already approved.

Notify: terminal bell on completion or failure. No email unless this prompt says so.

Out of scope:
- <downstream stages that wait for this one>

Assumptions (correct me if wrong):
- <host choice, retry count, what counts as transient>
```

Fill "Done when" with something the agent can check by itself (a file, an exit code, a queue state), because the point is that it reports completion without being asked. Fill "If it fails" explicitly: the default otherwise is to keep trying, which in the transcripts this skill was tuned on produced turns of 150+ tool calls.

