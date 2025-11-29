# Test all critical imports
try:
    from core.config import settings
    print("✓ core.config import works")
    
    from api.department_routers import department_router
    print("✓ department_router import works")
    
    from db.repository.department_repo import DepartmentRepository
    print("✓ DepartmentRepository import works")
    
    print(f"\nSettings loaded successfully:")
    print(f"  APP_NAME: {settings.APP_NAME}")
    print(f"  HOST: {settings.HOST}")
    print(f"  PORT: {settings.PORT}")
    
except ImportError as e:
    print(f"✗ Import failed: {e}")
