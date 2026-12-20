# NOVA Wallet integration — NOVA Hub / Telegram Market Bot

The repository now has a disabled-by-default server-side client at `integrations/nova_wallet.py`.

## Configuration (server secrets only)

- `NOVA_WALLET_ENABLED=false` (keep false until the Wallet is deployed and verified)
- `NOVA_WALLET_BASE_URL=https://worldbusiness.atwebpages.com/wallet`
- `NOVA_WALLET_API_KEY=<project-specific key>` (store only in the host secret manager)
- `NOVA_WALLET_TIMEOUT=8`

Do not commit API keys, copy them into chat, or expose them to browser/client code. Provision a separate Wallet project/API key for this repository; never share keys across projects.

## Current integration boundary

The client can create an order record, request checkout eligibility, and read order status. The current Wallet v1 has no enabled payment provider and no customer checkout flow; therefore creating an order is **not** payment and must not unlock a paid feature. Fulfilment must remain disabled until a provider is legally approved, its signed webhook/reconciliation is implemented, and the Wallet returns a verified paid/fulfilled state.

Amounts use integer `amount_minor` with an explicitly agreed currency unit (for Iran, do not mix IRR and IRT). Country must be the customer's actual country and must not be inferred from IP alone.

Critical Telegram rule: digital goods/services sold inside this bot or its Mini Apps must continue using Telegram Stars (XTR), with delivery only after `successful_payment`. This Wallet client explicitly rejects `telegram_digital`; do not route those purchases through bank/crypto/escrow methods. Wallet may be considered only for eligible non-Telegram external service sales.

## Example

```python
from integrations.nova_wallet import NovaWalletClient, NovaWalletError

wallet = NovaWalletClient()
try:
    order = wallet.create_order(
        external_order_id="your-unique-order-id",
        amount_minor=150000,
        currency="IRT",
        customer_country="IR",
        description="Service description",
        product_type="service",
    )
    # Keep the returned order_id for status polling.
    # Do NOT grant access based on status="created".
except NovaWalletError:
    # Fail closed: keep the product unpaid and report checkout unavailable.
    pass
```

