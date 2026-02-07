"""
Verification script to check backend setup and dependencies.
Run this script to verify the installation is correct.
"""
import sys
import os
from pathlib import Path


def check_python_version():
    """Verify Python version is 3.11+"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 11):
        print(f"❌ Python 3.11+ required, found {version.major}.{version.minor}")
        return False
    print(f"✅ Python version: {version.major}.{version.minor}.{version.micro}")
    return True


def check_dependencies():
    """Verify all required packages are installed"""
    required_packages = [
        "fastapi",
        "sqlmodel",
        "jose",
        "asyncpg",
        "uvicorn",
        "dotenv",
        "pydantic",
        "cryptography",
        "jwt",
        "httpx",
    ]

    all_installed = True
    for package in required_packages:
        try:
            if package == "dotenv":
                __import__("dotenv")
            elif package == "jose":
                __import__("jose")
            elif package == "jwt":
                __import__("jwt")
            else:
                __import__(package)
            print(f"✅ {package} installed")
        except ImportError:
            print(f"❌ {package} not installed")
            all_installed = False

    return all_installed


def check_files():
    """Verify all required files exist"""
    required_files = [
        "main.py",
        "db.py",
        "models.py",
        "schemas.py",
        "dependencies.py",
        "requirements.txt",
        ".env",
        ".env.example",
        "routes/__init__.py",
    ]

    all_exist = True
    backend_dir = Path(__file__).parent

    for file in required_files:
        file_path = backend_dir / file
        if file_path.exists():
            print(f"✅ {file} exists")
        else:
            print(f"❌ {file} missing")
            all_exist = False

    return all_exist


def check_env_variables():
    """Verify environment variables are set"""
    from dotenv import load_dotenv

    load_dotenv()

    required_vars = [
        "DATABASE_URL",
        "BETTER_AUTH_SECRET",
        "JWKS_URL",
        "FRONTEND_URL",
    ]

    all_set = True
    for var in required_vars:
        value = os.getenv(var)
        if value:
            # Mask sensitive values
            if "SECRET" in var or "URL" in var:
                masked = value[:10] + "..." if len(value) > 10 else "***"
                print(f"✅ {var} = {masked}")
            else:
                print(f"✅ {var} = {value}")
        else:
            print(f"❌ {var} not set")
            all_set = False

    return all_set


def check_imports():
    """Verify core modules can be imported"""
    modules = [
        ("main", "app"),
        ("db", "get_session"),
        ("models", "Task"),
        ("schemas", "TaskCreate"),
        ("dependencies", "get_current_user"),
    ]

    all_imports = True
    for module_name, attr in modules:
        try:
            module = __import__(module_name)
            if hasattr(module, attr):
                print(f"✅ {module_name}.{attr} can be imported")
            else:
                print(f"❌ {module_name}.{attr} not found")
                all_imports = False
        except Exception as e:
            print(f"❌ {module_name} import failed: {e}")
            all_imports = False

    return all_imports


def main():
    """Run all verification checks"""
    print("=" * 60)
    print("Backend Setup Verification")
    print("=" * 60)
    print()

    checks = [
        ("Python Version", check_python_version),
        ("Required Files", check_files),
        ("Dependencies", check_dependencies),
        ("Environment Variables", check_env_variables),
        ("Module Imports", check_imports),
    ]

    results = []
    for check_name, check_func in checks:
        print(f"\n{check_name}")
        print("-" * 60)
        result = check_func()
        results.append((check_name, result))

    print("\n" + "=" * 60)
    print("Summary")
    print("=" * 60)

    all_passed = True
    for check_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {check_name}")
        if not result:
            all_passed = False

    print("=" * 60)

    if all_passed:
        print("\n✅ All checks passed! Backend setup is complete.")
        print("\nTo start the server:")
        print("  python main.py")
        print("\nOr with uvicorn:")
        print("  uvicorn main:app --reload --host 0.0.0.0 --port 8000")
        return 0
    else:
        print("\n❌ Some checks failed. Please fix the issues above.")
        print("\nTo install dependencies:")
        print("  pip install -r requirements.txt")
        return 1


if __name__ == "__main__":
    sys.exit(main())
