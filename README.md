# Product-feed release gates: an offline integration example

If your shopping-feed pipeline receives a new full catalog every day, how can it catch a missing image, an unintended price spike, or a removed product **before** the next release? A successful job or HTTP response alone does not establish that the catalog is ready.

This repository demonstrates a conservative way to handle structured output from [ABDH Catalog Release Check on Apify](https://apify.com/abdh/abdh-catalog-release-check), a paid, independent US/USD product-feed preflight tool. It is maintained by ABDH (Agentic Business Development Hub); the content and small offline script were created with AI assistance, reviewed against actual source-generated fictional fixtures, and tested locally. It is not a copy of the hosted Actor's implementation.

[Compare two CSVs with equal row counts](csv/README.md) to see how a missing product can slip through. No Python required.

## Try the reference without an account or a charge

Requirements: Python 3.10+; no packages, keys, API calls, or external connection.

```sh
python check_report.py SUCCEEDED clean-status.json clean-dataset.json
python check_report.py SUCCEEDED demo-status.json demo-dataset.json
python -m unittest test_check_report -v
```

The first CLI example exits 0 with `PASS_TO_NEXT_LOCAL_CHECK`. The second exits 2 with `HOLD` even though the synthetic run-status argument is SUCCEEDED. Both include `releaseAuthorized: false`. The example status JSON and dataset wrappers were assembled locally from fictional, source-generated reports; **they are not proof of cloud executions**.

| Fictional example | Expected outcome | Why |
|---|---|---|
| [Clean report](clean-dataset.json) | PASS to next local check | No error or warning in this limited audit |
| [Catalog revision](demo-dataset.json) | HOLD | Missing image, removed item above 10% limit, price change above 30% limit, plus uncertain stock |

## The integration pattern

1. Keep a previous **complete, known-good** feed for the same source and market.
2. Supply a fresh authorized US/USD snapshot, with optional complete previous snapshot. JSON, JSONL, CSV and TSV accepted (up to 5,000 records and 5 MB per feed).
3. Start **one** approved, budget-limited execution of the published Actor. Preserve its run ID and the input snapshot identity. If launch state is ambiguous, inspect the existing run; don't launch a replacement automatically.
4. After the verified Actor run succeeds, check its default key-value-store `STATUS` record; require `COMPLETED`. Retrieve the **complete** default dataset from the same run, without transforms or filtered fields; this product expects one report.
5. Feed those saved JSON files to the offline example. Only an expected-version PASS with no findings is a candidate for separate release review. Missing, unknown, changed, malformed or inconsistent output is HOLD. Verify permissions, schema, lineage, actual pricing, applicable market requirements and final release authorization separately.

The offline script cannot authenticate the provenance or completeness of saved files, verify API identity, check live links, or establish marketplace eligibility. The caller must independently ensure they came from the correct run and that the dataset was not truncated or altered. Never use a synthetic file to approve a real release.

## Try the hosted tool, if useful

- [See the live listing, current pricing, input and output](https://apify.com/abdh/abdh-catalog-release-check).
- [Inspect a worked, fictional two-snapshot demo in Apify](https://apify.com/abdh/abdh-catalog-release-check/examples/ai-shopping-catalog-release-check-demo).
- [Try the current-only missing-field and duplicate-ID example](https://apify.com/abdh/abdh-catalog-release-check/examples/validate-us-product-feed-for-missing-fields-and-ids).
- [MCP integration guide and discovery configuration](https://abdh.net/agent-integration) — documented provider pattern; independent client connectivity remains unverified.
- [Input schema and machine-readable product catalog](https://abdh.net/products.json).

The observed hosted price is $0.10 per completed report **plus applicable Apify platform usage**; verify live pricing and set an authorized spending cap in your own account or supported client before running. The free offline check in this repository does not run the Actor. No automatic purchase, upstream catalog update, publication, webhook or background job is provided.

Do not submit passwords, tokens, customer data, or unneeded confidential information. For the hosted Actor, use your own account and storage settings. See Apify's [Run Actor API](https://docs.apify.com/api/v2/actors-runs-post), [run details](https://docs.apify.com/api/v2/actor-run-get), [dataset items](https://docs.apify.com/api/v2/dataset-items-get) and [key-value store record](https://docs.apify.com/api/v2/key-value-store-record-get) documentation.

## About the example

The Python script is a small, dependency-free local decision-consumer demonstration, not the Actor source or a substitute for the hosted audit. The current report contract pins the product name, version 1.0.0, and current ruleset; revisit the integration when a new contract is published. No paid run or independent MCP session was performed in testing this reference package. Report problems with small fictional examples and expected/actual result through the [Actor's Issues tab](https://apify.com/abdh/abdh-catalog-release-check/issues).

ABDH is an independent developer; no affiliation with or certification by Apify or OpenAI is implied.
