from app.db.session import SessionLocal
from app.models.user import User, UserRole
from app.core.security import get_password_hash

db = SessionLocal()

email = "admin@example.com"

existing_user = db.query(User).filter(User.email == email).first()

if existing_user:
    print("Admin user already exists")
else:
    admin_user = User(
        full_name="System Admin",
        email=email,
        hashed_password=get_password_hash("admin123"),
        role=UserRole.admin,
        is_active=True
    )
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)
    print("Admin created successfully")
    print("Email: admin@example.com")
    print("Password: admin123")

db.close()