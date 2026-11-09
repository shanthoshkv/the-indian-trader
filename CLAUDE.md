# The Indian trader

Skills in this repo analyze NSE and BSE only: equity cash, equity indices, and the equity and index futures and options on those two exchanges. MCX, NCDEX, crypto, and foreign listings are out. Say so and stop.

This is not a SEBI-registered research service and not investment advice. No skill places an order.

Numbers come from `python -m indian_market.cli` or from a file that command has checked. A field with `ok: false` stays blank. A `fixture` source is a sample. FII, DII, and delivery figures during the session are previous-session figures.

From the repo root:

```
$env:PYTHONPATH = "src"
python -m indian_market.cli resolve RELIANCE
```

Not sure which skill? Run `python -m indian_market.cli desk "question"` or use `indian-desk`. Setups live in `setup-card`, book documents in `book-notes`.

`book-notes` has no calculator. `book-risk` uses `book`. A limit, a case, or a hedge ratio the user did not supply stays blank. They do not end in a buy or a sell. `fetch` parses a file you have, or tries one public URL. A session folder uses `session-pack` and leaves a missing file blank. A failed download leaves the field blank. Do not fill it from memory. A command with no fixture leaves the field blank. Do not invent an order. A journal line, a scan row, or a ticket exists only when that command wrote it. BLOCK stops the chain. A backtest that ignores STT has no net. The exchange transaction charge is not inside that net. BSE equity cash uses `bse_txn_equity`. BSE futures and options stay blank. Stamp duty is quoted only when `buyer_state` is set.
