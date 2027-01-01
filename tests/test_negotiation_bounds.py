"""The clamp keeps a per-unit price inside the per-unit bounds.

`NegotiationBounds.floor_paise` and `ceiling_paise` are per-unit prices:
`strategies.merchant_counter_price()` returns a per-unit price, `engine.py`
passes it straight to `clamp_offer()`, and `Offer.price_paise` documents that
it is already clamped to `[floor, ceiling]`. The clamp therefore compares a
per-unit price with the per-unit bounds, whatever the quantity is.
"""
from __future__ import annotations

import pytest

from apps.api.negotiation.bounds import clamp_offer
from apps.api.negotiation.types import NegotiationActor, NegotiationBounds

FLOOR = 119900
CEILING = 149900


def _bounds(qty: int) -> NegotiationBounds:
    return NegotiationBounds("BAT-001", FLOOR, CEILING, qty)


@pytest.mark.parametrize("qty", [1, 2, 3, 10])
def test_price_above_the_ceiling_is_clamped_to_the_ceiling(qty):
    offer = clamp_offer(CEILING * 2, _bounds(qty), NegotiationActor.MERCHANT,
                        qty, "", 1)
    assert offer.price_paise == CEILING


@pytest.mark.parametrize("qty", [1, 2, 3, 10])
def test_price_below_the_floor_is_clamped_to_the_floor(qty):
    offer = clamp_offer(1, _bounds(qty), NegotiationActor.BUYER, qty, "", 1)
    assert offer.price_paise == FLOOR


@pytest.mark.parametrize("qty", [1, 2, 3, 10])
def test_price_inside_the_bounds_is_kept(qty):
    price = (FLOOR + CEILING) // 2
    offer = clamp_offer(price, _bounds(qty), NegotiationActor.MERCHANT, qty,
                        "", 1)
    assert offer.price_paise == price


def test_a_ceiling_offer_for_several_units_stays_at_the_ceiling():
    """The merchant anchors at the ceiling; quantity must not raise it."""
    offer = clamp_offer(CEILING, _bounds(2), NegotiationActor.MERCHANT, 2, "", 1)
    assert offer.price_paise == CEILING


def test_the_raw_price_is_kept_for_the_audit_trail():
    offer = clamp_offer(CEILING * 2, _bounds(2), NegotiationActor.MERCHANT, 2,
                        "", 1)
    assert offer.raw_price_paise == CEILING * 2
    assert offer.qty == 2
