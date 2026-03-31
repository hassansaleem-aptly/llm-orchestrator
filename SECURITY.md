# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 1.x     | ✅ Yes    |
| < 1.0   | ❌ No     |

## Reporting a Vulnerability

**Please do not open a public GitHub issue for security vulnerabilities.**

If you discover a security vulnerability, please report it privately:

1. Go to the **Security** tab of this repository.
2. Click **"Report a vulnerability"** to open a private advisory draft.
3. Fill in the details: affected version, description, reproduction steps, and potential impact.

We will acknowledge your report within **48 hours** and aim to release a patch within **7 days** for critical issues.

## Security Considerations

### API Keys
- Set `LLM_API_KEY` and `LLM_ADMIN_KEY` in your `.env` file before exposing the server.
- Never commit `.env` to version control — it is in `.gitignore` by default.
- The `/v1/internal/*` admin endpoints require `LLM_ADMIN_KEY` and should not be exposed publicly.

### Model Files
- Model weights (`.gguf`, `.safetensors`, `.bin`) are excluded from git via `.gitignore`.
- Never load models from untrusted sources — malicious model files can execute arbitrary code via `trust_remote_code`.

### Network Exposure
- By default the server binds to `0.0.0.0`. Use a reverse proxy (nginx, Caddy) with TLS in production.
- Consider firewall rules to restrict access to the API port.

### Docker
- The provided `Dockerfile` runs as a non-root user.
- Mount model volumes as read-only where possible.
