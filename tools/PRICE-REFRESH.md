# Weekly price refresh (scheduled task `localai-prices`)

Shopee blocks headless scraping, so prices are read in the shared Claude Chrome (CDP :9222).

1. Lease: `~/.config/aitoldyou/bin/heavy chrome -- sleep 900 &` (kill it when done).
2. For each product in `data/products.json`, open `url` in ONE new background tab (`mcp__chrome__new_page`), wait 4 s, read the price:
   `(document.body.innerText.replace(/\s+/g,' ').match(/รายงานสินค้า (฿[\d,]+(?: - ฿[\d,]+)?)/)||[])[1]`
   - A range (`฿a - ฿b`) means variants: click the variant named in `variant` (e.g. `1TB / SN7100`, RAM `24GB` + `512GB`) and read again.
   - Out of stock / listing gone / H1 no longer matches the product name → do NOT guess: leave the price, add a line to `data/price_issues.md`, and next run pick a replacement listing from a Mall shop (then regenerate the affiliate link at affiliate.shopee.co.th/offer/custom_link with Sub_id `localai`).
3. `python3 tools/update_prices.py '{"id": price, ...}'` (updates `checked`, history TSV, rebuilds `docs/`).
4. Also refresh: USD/THB (`curl -s https://open.er-api.com/v6/latest/USD`), subscription prices if a page changed, the PEA/MEA Ft for a new period (Jan–Apr 2570 from ~late Dec).
5. `git add -A && git commit -m "prices <date>" && git push`. Close the tab, release the lease.
Never: buy anything, click "add to cart", or log in again. Stop at the first captcha or warning.
