"""Server-side handoff to provider-hosted sandbox checkout."""

import base64
import json
from decimal import Decimal, InvalidOperation
from urllib.error import URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

import stripe
from django.conf import settings
from django.urls import reverse

PAYPAL_API = "https://api-m.sandbox.paypal.com"


class CheckoutUnavailable(Exception):
    pass


def plan_cents(hours):
    amount = str(settings.PLAN_PRICES.get(hours, ""))
    return (
        int(amount)
        if amount.isascii() and amount.isdigit() and 0 < len(amount) <= 9 and int(amount)
        else None
    )


def display_price(hours, lang):
    cents = plan_cents(hours)
    if cents is None:
        return ""
    amount = f"{cents // 100}.{cents % 100:02d}"
    return f"{amount.replace('.', ',')} €" if lang == "de" else f"€{amount}"


def providers(hours):
    if not settings.CHECKOUT_SANDBOX or plan_cents(hours) is None:
        return []
    available = []
    if settings.STRIPE_SECRET_KEY.startswith("sk_test_") and settings.STRIPE_PRICES.get(hours):
        available.append("stripe")
    if settings.PAYPAL_CLIENT_ID and settings.PAYPAL_CLIENT_SECRET and settings.PAYPAL_PLANS.get(hours):
        available.append("paypal")
    return available


def stripe_checkout(hours, return_url, cancel_url, lang):
    client = stripe.StripeClient(settings.STRIPE_SECRET_KEY, max_network_retries=1)
    price = client.v1.prices.retrieve(settings.STRIPE_PRICES[hours])
    if (
        price.livemode
        or not price.active
        or price.currency != "eur"
        or price.unit_amount != plan_cents(hours)
        or not price.recurring
        or price.recurring.interval != "month"
        or price.recurring.interval_count != 1
        or price.tax_behavior != "inclusive"
        or price.billing_scheme != "per_unit"
        or price.recurring.usage_type != "licensed"
        or price.transform_quantity
    ):
        raise CheckoutUnavailable
    session = client.v1.checkout.sessions.create(
        {
            "mode": "subscription",
            "adaptive_pricing": {"enabled": False},
            "line_items": [{"price": price.id, "quantity": 1}],
            "success_url": return_url,
            "cancel_url": cancel_url,
            "locale": lang,
        }
    )
    return session.url


def paypal_json(path, headers, data=None):
    request = Request(PAYPAL_API + path, data=data, headers=headers)
    with urlopen(request, timeout=8) as response:
        return json.load(response)


def paypal_checkout(hours, return_url, cancel_url, lang):
    identity = f"{settings.PAYPAL_CLIENT_ID}:{settings.PAYPAL_CLIENT_SECRET}".encode()
    token = paypal_json(
        "/v1/oauth2/token",
        {
            "Authorization": f"Basic {base64.b64encode(identity).decode()}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        urlencode({"grant_type": "client_credentials"}).encode(),
    )["access_token"]
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    plan_id = settings.PAYPAL_PLANS[hours]
    if not plan_id.startswith("P-") or not plan_id[2:].isalnum():
        raise CheckoutUnavailable
    plan = paypal_json(f"/v1/billing/plans/{plan_id}", headers)
    cycles = plan.get("billing_cycles", [])
    if plan.get("status") != "ACTIVE" or len(cycles) != 1:
        raise CheckoutUnavailable
    tax_rate = (plan.get("taxes") or {}).get("percentage", "0")
    cycle = cycles[0]
    price = cycle.get("pricing_scheme", {}).get("fixed_price", {})
    frequency = cycle.get("frequency", {})
    setup_fee = plan.get("payment_preferences", {}).get("setup_fee", {}).get("value", "0")
    if (
        cycle.get("tenure_type") != "REGULAR"
        or cycle.get("total_cycles") != 0
        or frequency.get("interval_unit") != "MONTH"
        or frequency.get("interval_count") != 1
        or price.get("currency_code") != "EUR"
        or Decimal(price["value"]) * 100 != plan_cents(hours)
        or Decimal(setup_fee) != 0
        or Decimal(tax_rate) != 0
    ):
        raise CheckoutUnavailable
    subscription = paypal_json(
        "/v1/billing/subscriptions",
        headers,
        json.dumps(
            {
                "plan_id": plan_id,
                "application_context": {
                    "return_url": return_url,
                    "cancel_url": cancel_url,
                    "locale": "de-DE" if lang == "de" else "en-US",
                },
            }
        ).encode(),
    )
    return next((link["href"] for link in subscription.get("links", []) if link["rel"] == "approve"), "")


def start_checkout(request, provider, hours, lang):
    if provider not in providers(hours):
        raise CheckoutUnavailable
    return_url = request.build_absolute_uri(reverse(f"{lang}:payment_return"))
    cancel_url = request.build_absolute_uri(reverse(f"{lang}:booking"))
    checkout = stripe_checkout if provider == "stripe" else paypal_checkout
    expected_host = "checkout.stripe.com" if provider == "stripe" else "www.sandbox.paypal.com"
    try:
        url = checkout(hours, return_url, cancel_url, lang)
        parsed = urlsplit(url or "")
    except (stripe.StripeError, URLError, TimeoutError, InvalidOperation, ValueError, KeyError) as error:
        raise CheckoutUnavailable from error
    if parsed.scheme != "https" or parsed.netloc != expected_host:
        raise CheckoutUnavailable
    return url
