from src.governance import hash_password, verify_password, can_access

def test_password_hash_and_verify():
    stored = hash_password("StrongPassword!123")
    assert verify_password("StrongPassword!123", stored)
    assert not verify_password("wrong", stored)

def test_role_permissions():
    assert can_access("admin", "governance")
    assert can_access("analyst", "sales")
    assert not can_access("executive", "customers")
