#!/usr/bin/env python3
"""
Initialize the database with tables and optionally create a test user
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import init_db, SessionLocal
from app.core.security import get_password_hash
from app.models.models import User


def create_test_user():
    """Create a test user for development"""
    db = SessionLocal()

    try:
        # Check if test user already exists
        existing_user = db.query(User).filter(User.username == "admin").first()

        if existing_user:
            print("Test user 'admin' already exists")
            return

        # Create admin user
        admin = User(
            email="admin@plantsai.com",
            username="admin",
            hashed_password=get_password_hash("admin123"),
            full_name="Admin User",
            language="es",
            is_active=True,
            is_superuser=True
        )

        db.add(admin)
        db.commit()
        db.refresh(admin)

        print(f"✅ Created admin user:")
        print(f"   Username: admin")
        print(f"   Password: admin123")
        print(f"   Email: admin@plantsai.com")

    except Exception as e:
        print(f"❌ Error creating test user: {e}")
        db.rollback()
    finally:
        db.close()


def main():
    """Main initialization function"""
    print("🌱 Initializing Plant Health Diagnostic Database...")

    try:
        # Initialize database tables
        init_db()
        print("✅ Database tables created successfully")

        # Create test user
        create_test_user()

        print("\n✨ Database initialization complete!")

    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
