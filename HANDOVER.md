# Preksha handover

The backend uses uv with FastAPI, Uvicorn, Pydantic, Psycopg, pytest and HTTPX. All six imports passed under Python 3.12.12. The frontend uses npm with Next.js, React and TypeScript. The dependency listing and Next.js CLI check passed. Both lockfiles are present. Application entry points and tests are pending.

Compose defines PostgreSQL 16 on 127.0.0.1:5433 with a named volume, user preksha, and databases preksha and preksha_test. The password is in the ignored root .env. The container passed its health check, and Psycopg authenticated from Windows to both databases.

Next design session: agree on the three-month projection output and split ownership of the projection function and example tests.
