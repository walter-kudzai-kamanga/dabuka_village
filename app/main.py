from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import Base, engine
from app.core.middleware import TenantMiddleware
from app.core.rate_limit import RateLimitMiddleware
from app.routers import auth, invoices, payments, expenses, reports, webhooks
from app.models import owner, property, resident, invoice, subscription, payment, tenant, user

app = FastAPI(title="Dabuka Village")

# CORS settings
CORS_ORIGINS = [
    "http://localhost",
    "http://localhost:3000",  # Common frontend port
    "http://127.0.0.1",
    "http://127.0.0.1:3000",
]

app.add_middleware(TenantMiddleware)
app.add_middleware(RateLimitMiddleware)

Base.metadata.create_all(bind=engine)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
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
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)