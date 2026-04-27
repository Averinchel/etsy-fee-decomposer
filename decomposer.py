"""
etsy-fee-decomposer

Pulls a shop's transaction data via Etsy Open API v3 and decomposes the
aggregated `amount_fees` field into per-component breakdown using the
documented formulas in Etsy's Fees & Payments Policy.

Personal research script. Read-only `transactions_r` scope.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from decimal import Decimal

# ─── Documented fee formulas (per Etsy Fees & Payments Policy) ───────────

# Per-listing renewal fee, fixed amount per unit sold
LISTING_FEE = Decimal("0.20")

# Transaction fee — applied to item + shipping + gift wrap
TRANSACTION_FEE_RATE = Decimal("0.065")

# Payment processing — varies by seller country. US shown.
PROCESSING_FEE_RATE_US = Decimal("0.03")
PROCESSING_FEE_FLAT_US = Decimal("0.25")

# Offsite Ads — depends on shop's trailing-365-day sales tier
OA_RATE_BELOW_10K = Decimal("0.15")  # under $10K trailing
OA_RATE_AT_OR_ABOVE_10K = Decimal("0.12")  # $10K+ trailing (mandatory)
OA_PER_ORDER_CAP = Decimal("100.00")

# Currency conversion — when listing currency != payout currency
CURRENCY_CONVERSION_RATE = Decimal("0.025")


@dataclass
class FeeBreakdown:
    """Per-order decomposed fee structure."""

    grandtotal: Decimal
    listing_fee: Decimal
    transaction_fee: Decimal
    processing_fee: Decimal
    offsite_ads_fee: Decimal
    currency_conversion: Decimal
    regulatory_fee: Decimal

    @property
    def total(self) -> Decimal:
        return (
            self.listing_fee
            + self.transaction_fee
            + self.processing_fee
            + self.offsite_ads_fee
            + self.currency_conversion
            + self.regulatory_fee
        )


def decompose_order(
    *,
    grandtotal: Decimal,
    is_offsite_ads_attributed: bool,
    shop_above_10k: bool,
    payment_currency_differs: bool = False,
    regulatory_fee_rate: Decimal = Decimal("0"),
) -> FeeBreakdown:
    """Apply documented fee formulas to a single order's grandtotal."""

    transaction_fee = (grandtotal * TRANSACTION_FEE_RATE).quantize(Decimal("0.01"))

    processing_fee = (
        grandtotal * PROCESSING_FEE_RATE_US + PROCESSING_FEE_FLAT_US
    ).quantize(Decimal("0.01"))

    if is_offsite_ads_attributed:
        oa_rate = OA_RATE_AT_OR_ABOVE_10K if shop_above_10k else OA_RATE_BELOW_10K
        oa_fee = min(grandtotal * oa_rate, OA_PER_ORDER_CAP).quantize(Decimal("0.01"))
    else:
        oa_fee = Decimal("0")

    currency_fee = (
        (grandtotal * CURRENCY_CONVERSION_RATE).quantize(Decimal("0.01"))
        if payment_currency_differs
        else Decimal("0")
    )

    regulatory_fee = (grandtotal * regulatory_fee_rate).quantize(Decimal("0.01"))

    return FeeBreakdown(
        grandtotal=grandtotal,
        listing_fee=LISTING_FEE,
        transaction_fee=transaction_fee,
        processing_fee=processing_fee,
        offsite_ads_fee=oa_fee,
        currency_conversion=currency_fee,
        regulatory_fee=regulatory_fee,
    )


def fetch_transactions(api_key: str, shop_id: str) -> list[dict]:
    """Fetch transactions for the authorized shop via Open API v3.

    Placeholder — implementation pending Personal Access approval.
    Will use `requests` against /v3/application/shops/{shop_id}/transactions
    with the `transactions_r` scope token, paginated, with caching per Section 1
    of Etsy API Terms of Use.
    """
    raise NotImplementedError(
        "Awaiting Personal Access approval — see README.md status section."
    )


def main() -> None:
    """Local CLI entry point — reads API key from .env, runs decomposition."""
    api_key = os.environ.get("ETSY_API_KEY")
    if not api_key:
        raise SystemExit(
            "Set ETSY_API_KEY in .env (see .env.example once Personal Access approved)."
        )

    # Demo decomposition on a hypothetical order, useful for validating the
    # formula logic before any API integration.
    example = decompose_order(
        grandtotal=Decimal("39.98"),
        is_offsite_ads_attributed=True,
        shop_above_10k=True,
    )
    print(f"Grandtotal: ${example.grandtotal}")
    print(f"  Listing fee:    -${example.listing_fee}")
    print(f"  Transaction:    -${example.transaction_fee}")
    print(f"  Processing:     -${example.processing_fee}")
    print(f"  Offsite Ads:    -${example.offsite_ads_fee}")
    print(f"  Currency conv:  -${example.currency_conversion}")
    print(f"  Regulatory:     -${example.regulatory_fee}")
    print(f"  ─────────────────────")
    print(f"  Total fees:     -${example.total}")
    print(f"  Net to seller:  ${example.grandtotal - example.total}")


if __name__ == "__main__":
    main()
