# etsy-fee-decomposer

Personal exploration project. Decomposing Etsy's aggregated `amount_fees`
field from Open API v3 into its component parts (listing fee, transaction
fee, payment processing, Offsite Ads attribution) using Etsy's documented
Fees & Payments Policy formulas.

## Background

Etsy returns one aggregated `amount_fees` value per transaction in the
Payments endpoint. For sellers preparing taxes or analyzing profitability,
the breakdown matters — but it isn't surfaced. This script reverse-engineers
the decomposition from the documented fee structure.

## Status

Personal research project. Plan to validate the decomposition logic against
ledger entries from up to 5 consenting beta shops belonging to people who
run Etsy stores and want to verify their own fee calculations against the
API output. This is within the Personal Access limit of 5 shops and is
research/educational use.

Awaiting Personal Access approval. No live integrations yet.

## Stack

- Python 3.11+
- Etsy Open API v3 (read-only `transactions_r` scope)
- `requests` for API calls
- `pandas` for local CSV analysis

## Fee components being decomposed

Per [Etsy Fees & Payments Policy](https://www.etsy.com/legal/fees/):

| Component | Rate | Base |
|---|---|---|
| Listing fee | $0.20 per renewal | Per listing per renewal |
| Transaction fee | 6.5% | Item + shipping + gift wrap |
| Payment processing (US) | 3% + $0.25 | Order grandtotal |
| Offsite Ads | 12% (≥$10K) or 15% (<$10K), capped $100/order | Order grandtotal |
| Currency conversion | 2.5% | When listing/payout currencies differ |
| Regulatory operating fee | 0.29%–2.27% by country | Order subtotal |

The decomposer attempts to match each component against the aggregated
`amount_fees` value to validate that the documented formulas reconstruct
what Etsy actually charges.

## Compliance with Etsy API Terms of Use

- Section 1 caching: results cached locally per Etsy's documented caching
  windows; no aggressive polling.
- Section 6 trademark distinction: this repository and any derivative work
  clearly distinguish themselves from Etsy. The term "Etsy" appears here
  only as a reference to the platform's documented APIs and policies; this
  is not an Etsy-endorsed or Etsy-affiliated project.

## License

MIT (see [LICENSE](LICENSE))
