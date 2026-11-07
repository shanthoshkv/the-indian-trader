---
name: paper-note
description: >
  Points at a public paper or a hedge-fund note and keeps that result out
  of an NSE or BSE order. Use when the user asks for a research paper or a
  hedge fund paper. No calculator. NSE and BSE only.
---

# Paper note

This skill has no calculator. The desk command is `none`. In this repo a skill is the agent. The Indian desk routes the question. There is no second agent runtime and no broker.

Not investment advice. A paper is not an order.

## Steps

1. Read `references.md` in this folder. Quote the title and the URL. Say what the page is in your own words. Do not paste the abstract. Do not download the PDF or a trading book into this repo.
2. A result from a US, global, currency, bond, or commodity sample is not an NSE or BSE signal. MCX stays out.
3. If the user already has closes for one NSE or BSE symbol, open `price-momentum` and run `setup --name momentum`. Do not rank a universe. Do not compute a discounted cash flow or a hedge ratio.
4. Leave a field blank when the file does not contain it.

## Output

```
Paper · TITLE
URL:
What it is: one line in your own words
NSE/BSE use: none, unless a setup command in this repo printed a figure
Not investment advice.
```

Missing: the PDF is not in this repo. A trading book is not in this repo.
