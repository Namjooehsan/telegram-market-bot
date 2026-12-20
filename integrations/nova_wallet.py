"""NOVA Wallet server-to-server client (disabled by default).

This client creates and reads order records only. It never treats a created order
as paid and never grants entitlements. Fulfilment requires a separately verified
provider event or authorized reconciliation.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


class NovaWalletError(RuntimeError):
    pass


class NovaWalletClient:
    def __init__(self) -> None:
        self.base_url = os.getenv("NOVA_WALLET_BASE_URL", "").strip().rstrip("/")
        self.api_key = os.getenv("NOVA_WALLET_API_KEY", "").strip()
        self.enabled = os.getenv("NOVA_WALLET_ENABLED", "false").lower() == "true"
        self.timeout = max(3, min(20, int(os.getenv("NOVA_WALLET_TIMEOUT", "8"))))

    def _request(self, method: str, path: str, payload: dict[str, Any] | None = None,
                 idempotency_key: str | None = None) -> dict[str, Any]:
        if not self.enabled:
            raise NovaWalletError("NOVA Wallet integration is disabled")
        if not self.base_url.startswith("https://") or not self.api_key:
            raise NovaWalletError("NOVA Wallet HTTPS URL/API key is not configured")
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        headers = {"Accept": "application/json", "X-API-Key": self.api_key}
        if body is not None:
            headers["Content-Type"] = "application/json"
        if idempotency_key:
            headers["Idempotency-Key"] = idempotency_key[:120]
        request = urllib.request.Request(self.base_url + path, data=body,
                                         headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read(1024).decode("utf-8", "replace")
            raise NovaWalletError(f"Wallet HTTP {exc.code}: {detail}") from exc
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            raise NovaWalletError(f"Wallet request failed: {exc}") from exc
        if not isinstance(result, dict):
            raise NovaWalletError("Wallet returned an invalid response")
        return result

    def create_order(self, *, external_order_id: str, amount_minor: int,
                     currency: str, customer_country: str,
                     description: str, product_type: str = "service") -> dict[str, Any]:
        if product_type == "telegram_digital":
            raise NovaWalletError(
                "Telegram digital goods/services must use Telegram Stars (XTR), not NOVA Wallet"
            )
        if product_type not in {"service", "physical", "subscription", "donation"}:
            raise NovaWalletError("Unsupported product_type")
        if not isinstance(amount_minor, int) or amount_minor < 1:
            raise NovaWalletError("amount_minor must be a positive integer")
        if len(external_order_id) > 120 or not external_order_id:
            raise NovaWalletError("external_order_id is required (max 120 chars)")
        payload = {
            "external_order_id": external_order_id,
            "amount_minor": amount_minor,
            "currency": currency.upper(),
            "customer_country": customer_country.upper(),
            "product_type": product_type,
            "description": description[:500],
        }
        return self._request("POST", "/api/v1/orders.php", payload,
                             idempotency_key=external_order_id)

    def checkout_options(self, *, customer_country: str, currency: str,
                         product_type: str = "service") -> dict[str, Any]:
        if product_type == "telegram_digital":
            raise NovaWalletError("Use Telegram Stars (XTR) for Telegram digital goods")
        payload = {
            "customer_country": customer_country.upper(),
            "currency": currency.upper(),
            "product_type": product_type,
        }
        return self._request("POST", "/api/v1/checkout-options.php", payload)

    def get_order_status(self, order_id: str) -> dict[str, Any]:
        query = urllib.parse.urlencode({"order_id": order_id})
        return self._request("GET", "/api/v1/order-status.php?" + query)
