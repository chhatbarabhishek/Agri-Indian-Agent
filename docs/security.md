# Security Implementation

## Authentication
- JWT access tokens (60 min expiry) + refresh tokens (7 days)
- bcrypt password hashing (work factor ~12)
- Token type validation (prevents refresh tokens used as access tokens)

## Authorization
- Role-based access control: FARMER | BUYER | ADMIN
- All private APIs protected with `get_current_user` dependency
- Admin-only routes use `RequireAdmin` dependency

## Input Validation
- All request bodies validated with Pydantic schemas
- String fields have max_length constraints
- Email, phone patterns validated
- File upload: content-type checked, size limited (10MB), extension validated

## SQL Injection Prevention
- SQLAlchemy ORM with parameterized queries
- No raw SQL string concatenation

## File Upload Security
- Content-type validation (JPEG/PNG/WebP only)
- PIL image verification (rejects non-image files)
- Files saved with UUID filenames (no user-controlled paths)
- Separate upload directory outside web root

## Rate Limiting
- slowapi middleware: 60 requests/minute per IP (configurable)
- Authentication endpoints are rate-limited

## CORS
- Explicit origin whitelist via `CORS_ORIGINS` environment variable
- Never `allow_origins=["*"]` in production

## Secrets Management
- All credentials via environment variables
- `.env.example` shows keys without values
- IBM Secrets Manager for production deployment
- Never commit `.env` to version control

## Audit Logging
- All user actions logged to `audit_logs` table
- Agent actions logged to `agent_logs` table
- Structured JSON logging via `utils/logger.py`

## XSS / CSRF
- React frontend escapes all output by default
- API is stateless JWT (no cookie sessions) — CSRF not applicable
- Security headers set via Nginx: X-Content-Type-Options, X-Frame-Options, X-XSS-Protection

## AI Safety
- LLM outputs validated against Pydantic schemas
- Granite cannot create/modify database records directly
- All AI recommendations include confidence levels and disclaimers
- Demo data clearly labelled — never presented as live market data
