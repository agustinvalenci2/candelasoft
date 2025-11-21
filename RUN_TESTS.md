# Quick Test Commands

## Setup (one time)
```powershell
pip install -r requirements.txt
python manage.py migrate
```

## Run Tests

### PowerShell (Windows)
```powershell
# Set environment variable
$env:DJANGO_SETTINGS_MODULE="technical.settings"

# Run all tests
pytest -v

# Run with coverage
pytest --cov=api.services --cov=api.serializers --cov-report=html

# Run specific test file
pytest api/tests/test_user_service.py -v

# Run specific test
pytest api/tests/test_user_service.py::TestUserService::test_create_user -v
```

### Bash/Linux
```bash
# Set environment variable
export DJANGO_SETTINGS_MODULE=technical.settings

# Run all tests
pytest -v
```

## Test Results
- ✅ **67 tests** - All passing
- 📊 **96% coverage** (Services: 100%, Serializers: 89%)
- ⚡ **~12 seconds** execution time

## Test Files
- `test_user_service.py` - 14 tests for UserService
- `test_access_request_service.py` - 28 tests for AccessRequestService
- `test_serializers.py` - 25 tests for all serializers

## Common Options
```powershell
pytest -v                    # Verbose output
pytest -x                    # Stop on first failure
pytest -k "approve"          # Run tests matching pattern
pytest --lf                  # Run last failed tests
pytest --reuse-db            # Reuse test database (faster)
pytest --cov-report=html     # Generate HTML coverage report
```
