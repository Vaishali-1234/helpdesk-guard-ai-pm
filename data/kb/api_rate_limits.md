# REST API Rate Limits & Authentication

## Generating an API Key
Navigate to **Settings > Integrations > Developer Tokens** and click **Create API Token**. Tokens inherit the permissions of the creating user or service account and must be sent via the `Authorization: Bearer <token>` header.

## Rate Limits
* **Pro Plan:** Up to **60 requests per minute** per token.
* **Team Plan:** Up to **180 requests per minute** per token.
* Exceeding the limit returns HTTP `429 Too Many Requests` with a `Retry-After` header in seconds. Use exponential backoff when retrying automated sync jobs.
