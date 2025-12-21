from fastapi import FastAPI
from app.core.database import Base, engine
from app.core.middleware import TenantMiddleware
from app.core.rate_limit import RateLimitMiddleware
from app.routers import auth, invoices, payments, expenses, reports, webhooks
from app.models import owner, property, resident, invoice, subscription, payment, tenant, user
app = FastAPI(title="Dabuka Village")

app.add_middleware(TenantMiddleware)
app.add_middleware(RateLimitMiddleware)

Base.metadata.create_all(bind=engine)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth.router)
app.include_router(invoices.router)
app.include_router(payments.router)
app.include_router(expenses.router)
app.include_router(reports.router)
app.include_router(webhooks.router)

@app.get("/")
def read_root():
    return {"message": "Dabuka Village API"}
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)