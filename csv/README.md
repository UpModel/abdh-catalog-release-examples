# Five rows yesterday, five today. Which product disappeared?

Compare the fictional [previous feed](yesterday.csv) and [current feed](today.csv) by item_id. Equal counts hide a missing tray because a desk pad took its place. The lamp also went from $29.95 to $59.95.

| Current file | Previous file | Saved local result |
| --- | --- | --- |
| today.csv | none | [PASS](single-report.json) |
| today.csv | yesterday.csv | [BLOCK](paired-report.json) |
| corrected.csv | yesterday.csv | [PASS](corrected-report.json) |

The new desk pad was intentional in this example. Restoring the tray and correcting the price leaves six products. With a 10% removal threshold and 30% price threshold, the second check flags both changes. CSV line numbers include the header.

## Try the file preparation free

Download the raw CSVs and the [offline preparation ZIP](https://abdh.net/). Extract it and open ABDH-Catalog-Prep.html. Select the files in the order shown above. Leave thresholds unchanged. Review the inputs before confirming and saving JSON. These files use an array for target_countries, encoded as `"[""US""]"` in CSV. Keep product IDs as text.

The offline page prepares input. The saved results above came from local ABDH tests with fictional data. Inspect them here without starting a hosted run. We maintain this example and the paid tool.

For your own US/USD feed, read the [field and pricing guide](https://abdh.net/catalog-release-guide) first. Use complete, authorized files with stable IDs. Exclude private customer data and credentials. Check current charges and set a spending limit in your own Apify account before running once. Hosted reports currently cost $0.10 each plus applicable usage. A PASS does not certify acceptance by a marketplace.
