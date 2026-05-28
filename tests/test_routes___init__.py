import pytest

def test_import_routes_package():
    """Happy path: routes package should be importable without errors."""
    try:
        import routes
    except Exception as e:
        pytest.fail(f"Failed to import routes package: {e}")
    assert routes is not None

def test_routes_package_has_no_unintended_exports():
    """Edge case: empty __init__.py should not leak any public symbols."""
    import routes
    expected_dunder = {'__doc__', '__file__', '__loader__', '__name__', '__package__', '__path__', '__spec__'}
    actual_attributes = set(dir(routes))
    # Filter out standard dunder attributes
    extra = actual_attributes - expected_dunder
    # If any extra attributes are callable and not dunder, that's unintended
    for attr in extra:
        obj = getattr(routes, attr)
        if callable(obj) and not attr.startswith('__'):
            pytest.fail(f"Unexpected callable symbol '{attr}' found in empty routes package")