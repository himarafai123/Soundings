# Production deployment

The local management command defaults to config.local, which enables debugging, creates a private .local-key and uses SQLite. Never expose that configuration publicly. The WSGI and ASGI entry points default to config.production. Set the same settings module for builds and management commands.

## Environment

Set these through the hosting provider's secret manager. No dotenv loader is required or included.

| Variable | Value |
| --- | --- |
| DJANGO_SETTINGS_MODULE | config.production |
| DJANGO_SECRET_KEY | A unique random secret of at least 50 characters |
| DJANGO_ALLOWED_HOSTS | Exact public hostnames, comma separated, without URL schemes |
| DATABASE_URL | Private PostgreSQL connection URI with a dedicated database user. TLS is required. |
| TRUST_PROXY | Set to 1 only behind a trusted proxy that strips incoming X-Forwarded-Proto, supplies the correct scheme and blocks direct origin access. |
| HSTS_SUBDOMAINS | Optional. Set to 1 only when all subdomains support HTTPS. |
| HSTS_PRELOAD | Optional. Set to 1 only after assessing preload eligibility and long-term domain impact. Also requires HSTS_SUBDOMAINS. |

Generate the secret locally with `python -c "import secrets; print(secrets.token_urlsafe(64))"`. Never commit it. Use a managed database with backups and verify database server identity using your provider's CA configuration. Limit database network access to your app.

## Release

Install Python 3.12 on a Linux service. Supply the environment before running these commands.

```sh
python -m pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py check --deploy
python manage.py migrate --noinput
gunicorn config.wsgi:application --bind "0.0.0.0:${PORT:-8000}" --workers 2
```

Run migrations once per release. Use the final line as the service start command. The default one-year HSTS policy applies to the configured host. Django may report W005 and W021 for the optional subdomain and preload choices. Review those against the domain you control before enabling either.

## Security and operations

- Test HTTPS, domain redirects, static assets, sign-up, login, logout and isolation across two independent accounts on staging.
- Sign-in attempts are tracked by IP. Five failures trigger a 15-minute cooldown. Ensure the server sees the real client IP from a trusted network boundary. A shared proxy address can cause a shared lockout. TRUST_PROXY affects scheme handling only.
- Configure request size and rate limits at the edge, especially for registration and login. The application has no email verification, self-service password reset or registration quota. Decide how to handle recovery before accepting real users.
- Schedule expired session cleanup with `python manage.py clearsessions`. Review authentication log retention, monitor failed requests, update dependencies regularly and test backup restoration.
- Keep debug mode off. Session and CSRF cookies require HTTPS in production. State changes require POST and CSRF validation. The content security policy limits resources to the application origin.
- Run the automated suite against a disposable test environment. Never use production credentials for development or tests.
