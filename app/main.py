from fastapi import FastAPI
from app.core.database import Base, engine
from app.core.middleware import TenantMiddleware
from app.core.rate_limit import RateLimitMiddleware
from app.routers import auth, invoices, payments, expenses, reports, webhooks

app = FastAPI(title="Dabuka Village - Multi-Tenant Accounting SaaS")

app.add_middleware(TenantMiddleware)
app.add_middleware(RateLimitMiddleware)

Base.metadata.create_all(bind=engine)

app.include_router(auth.router)
app.include_router(invoices.router)
app.include_router(payments.router)
app.include_router(expenses.router)
app.include_router(reports.router)
app.include_router(webhooks.router)
