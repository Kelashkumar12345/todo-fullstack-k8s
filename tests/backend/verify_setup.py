"""
Verification script to check if the test environment is properly set up.

Run this before executing tests to ensure all dependencies are installed.
"""
import sys


def check_import(module_name: str, package_name: str = None) -> bool:
    """
    Check if a module can be imported.

    Args:
        module_name: Name of the module to import
        package_name: Optional package name for installation instructions

    Returns:
        bool: True if import successful, False otherwise
    """
    try:
        __import__(module_name)
        print(f"✓ {module_name}")
        return True
    except ImportError:
        pkg = package_name or module_name
        print(f"✗ {module_name} (install with: pip install {pkg})")
        return False


def main():
    """Run all verification checks."""
    print("=" * 50)
    print("Backend Test Environment Verification")
    print("=" * 50)
    print()

    print("Checking required dependencies...")
    print()

    all_good = True

    # Core testing
    print("Core Testing:")
    all_good &= check_import("pytest")
    all_good &= check_import("pytest_asyncio", "pytest-asyncio")
    print()

    # FastAPI and related
    print("FastAPI Framework:")
    all_good &= check_import("fastapi")
    all_good &= check_import("pydantic")
    all_good &= check_import("uvicorn")
    print()

    # Database
    print("Database:")
    all_good &= check_import("sqlmodel")
    all_good &= check_import("sqlalchemy")
    all_good &= check_import("aiosqlite")
    print()

    # HTTP client
    print("HTTP Client:")
    all_good &= check_import("httpx")
    print()

    # JWT
    print("JWT Authentication:")
    all_good &= check_import("jose", "python-jose[cryptography]")
    all_good &= check_import("jwt", "PyJWT")
    all_good &= check_import("cryptography")
    print()

    # Backend modules
    print("Backend Modules:")
    try:
        sys.path.insert(0, "D:\\todo-fullstack")
        all_good &= check_import("backend.main")
        all_good &= check_import("backend.models")
        all_good &= check_import("backend.db")
        all_good &= check_import("backend.dependencies")
        all_good &= check_import("backend.schemas")
    except ImportError as e:
        print(f"✗ Backend modules not accessible: {e}")
        print("  Make sure PYTHONPATH includes the project root")
        all_good = False
    print()

    # Summary
    print("=" * 50)
    if all_good:
        print("✓ All dependencies are installed correctly!")
        print()
        print("You can now run tests with:")
        print("  pytest")
        print("  ./run_tests.sh")
        print("  run_tests.bat")
        return 0
    else:
        print("✗ Some dependencies are missing.")
        print()
        print("Install missing dependencies with:")
        print("  pip install -r ../requirements.txt")
        print("  pip install -r ../../backend/requirements.txt")
        return 1


if __name__ == "__main__":
    sys.exit(main())
