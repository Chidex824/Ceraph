# Ceraph backend

Django payment API scaffold. Live payment processing is deliberately disabled until the Nexus Global Payments and Nexus Africa operators provide participant access, sandbox credentials, and their current API specifications.

## Run locally

From the repository root:

```powershell
python ceraph-backend/manage.py migrate
python ceraph-backend/manage.py runserver
```

The local development settings use a development-only secret key. Production must set `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=false`, and `DJANGO_ALLOWED_HOSTS`.

## API

- `GET /api/v1/payments/rails/` reports whether a rail is enabled. Both rails currently report disabled.
- `POST /api/v1/payments/quotes/` validates a quote request, then returns `503` until an operator-backed quote adapter is configured.
- `POST /api/v1/payments/transfers/` requires an authenticated Django session and a UUID `Idempotency-Key` header. It returns `503` until an operator-backed transfer adapter is configured. No payment is created while unavailable.

Quote and transfer JSON request:

```json
{
  "transfer_type": "individual_to_individual",
  "sender_country": "NG",
  "recipient_country": "KE",
  "sender_currency": "NGN",
  "recipient_currency": "KES",
  "amount": "1250.00"
}
```

`transfer_type` also accepts `country_to_country`. Country and currency values use ISO alpha-2 and alpha-3 codes. Amounts are decimal strings to avoid binary floating-point rounding.

A live quote adapter must return the actual recipient amount, FX rate, any FX markup, platform fee, third-party fees, quote expiry, and the currency route. The route must be verified by the operator; the client cannot declare that a payment avoids USD. Never represent a quote or transfer as successful based only on local validation.

## Integration still required

The API currently has no payment persistence, FX source, settlement account, country-corridor registry, or Nexus network calls. Before enabling a rail, implement its adapter against the operator's official sandbox contract, add webhook signature verification and idempotent status handling, and complete security/compliance review. Do not put credentials in source control; configure them through the deployment secret manager.
