from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from datetime import datetime, timedelta
import json

# Import your models
from app.core.database import Base
from app.models.tenant import Tenant, SubscriptionStatus
from app.models.invoice import Invoice

# Database connection
DATABASE_URL = "postgresql://user:wale@localhost:5432/dabuka_village"
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_test_tenant(session):
    """Create a test tenant if it doesn't exist"""
    # Check if test tenant already exists
    existing_tenant = session.query(Tenant).filter_by(name="Test Community").first()
    if existing_tenant:
        print(f"Test tenant already exists with ID: {existing_tenant.id}")
        return existing_tenant
    
    # Create a new test tenant
    tenant = Tenant(
        id="test-tenant-123",
        name="Test Community",
        slug="test-community",
        description="A test community for development purposes",
        email="test@example.com",
        phone="+1234567890",
        address="123 Test St, Testville",
        subscription_status=SubscriptionStatus.ACTIVE,
        subscription_plan="premium",
        subscription_start=datetime.utcnow(),
        max_users=100,
        max_properties=1000,
        max_invoices_per_month=10000
    )
    
    session.add(tenant)
    session.commit()
    print(f"Created test tenant with ID: {tenant.id}")
    return tenant

def create_test_invoices(session, tenant_id):
    """Create test invoices for the given tenant"""
    # Check if test invoices already exist
    existing_invoices = session.query(Invoice).filter_by(tenant_id=tenant_id).count()
    if existing_invoices > 0:
        print(f"{existing_invoices} test invoices already exist for tenant {tenant_id}")
        return
    
    # Create test invoices
    today = datetime.utcnow().date()
    
    invoices = [
        {
            "id": f"INV-{today.year}-{1:03d}",
            "date": today - timedelta(days=15),
            "due_date": today + timedelta(days=15),
            "amount": 1250.00,
            "status": "unpaid",
            "description": f"Monthly Service Fee - {today.strftime('%B %Y')}",
            "items": [
                {"name": "Electricity", "amount": 450.00, "quantity": 1},
                {"name": "Water", "amount": 200.00, "quantity": 1},
                {"name": "Maintenance", "amount": 400.00, "quantity": 1},
                {"name": "Security", "amount": 200.00, "quantity": 1}
            ]
        },
        {
            "id": f"INV-{today.year}-{2:03d}",
            "date": today - timedelta(days=45),
            "due_date": today - timedelta(days=15),
            "paid_date": today - timedelta(days=20),
            "amount": 1180.00,
            "status": "paid",
            "description": f"Monthly Service Fee - {(today - timedelta(days=30)).strftime('%B %Y')}",
            "items": [
                {"name": "Electricity", "amount": 420.00, "quantity": 1},
                {"name": "Water", "amount": 180.00, "quantity": 1},
                {"name": "Maintenance", "amount": 400.00, "quantity": 1},
                {"name": "Security", "amount": 180.00, "quantity": 1}
            ]
        }
    ]
    
    for inv_data in invoices:
        invoice = Invoice(
            id=inv_data["id"],
            tenant_id=tenant_id,
            date=inv_data["date"],
            due_date=inv_data["due_date"],
            amount=inv_data["amount"],
            status=inv_data["status"],
            description=inv_data["description"],
            items=inv_data["items"],
            paid_date=inv_data.get("paid_date")
        )
        session.add(invoice)
    
    session.commit()
    print(f"Created {len(invoices)} test invoices for tenant {tenant_id}")

def main():
    db = SessionLocal()
    try:
        # Create test tenant
        tenant = create_test_tenant(db)
        
        # Create test invoices
        create_test_invoices(db, tenant.id)
        
        print("Test data created successfully!")
        print(f"You can now test the API with X-Tenant-ID: {tenant.id}")
    except Exception as e:
        print(f"Error creating test data: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    main()
