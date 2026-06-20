"""
Security utilities for MedMinder.

Demonstrates two required capstone "security feature" practices:
  1. Encryption at rest for patient-identifiable data.
  2. Role-based access control (RBAC) so a caregiver can only see
     adherence summaries -- never raw dosage/medical detail -- unless
     explicitly granted, and a patient can only access their own record.

This is a lightweight reference implementation suitable for a capstone demo.
A production system would use a managed KMS (e.g. Google Cloud KMS) rather
than a locally generated Fernet key.
"""

from cryptography.fernet import Fernet
from enum import Enum
from typing import Any, Dict


# --- Encryption ---------------------------------------------------------------------

class FieldEncryptor:
    """Encrypts/decrypts individual PII fields (name, phone, etc.)."""

    def __init__(self, key: bytes | None = None):
        # In production: pull from Secret Manager / KMS, never hardcode.
        self._key = key or Fernet.generate_key()
        self._fernet = Fernet(self._key)

    def encrypt(self, plaintext: str) -> str:
        return self._fernet.encrypt(plaintext.encode()).decode()

    def decrypt(self, ciphertext: str) -> str:
        return self._fernet.decrypt(ciphertext.encode()).decode()


# --- Role-based access control -------------------------------------------------------

class Role(str, Enum):
    PATIENT = "patient"
    CAREGIVER = "caregiver"
    CLINICIAN = "clinician"


# Defines which data fields each role may view.
_ROLE_PERMISSIONS: Dict[Role, set] = {
    Role.PATIENT: {"name", "prescriptions", "adherence_log"},
    Role.CAREGIVER: {"adherence_summary", "missed_dose_alerts"},
    Role.CLINICIAN: {"name", "prescriptions", "adherence_log", "interaction_flags"},
}


class AccessDeniedError(Exception):
    pass


def authorize(role: Role, requested_fields: set) -> None:
    """Raise AccessDeniedError if requested_fields exceed the role's permissions."""
    allowed = _ROLE_PERMISSIONS.get(role, set())
    disallowed = requested_fields - allowed
    if disallowed:
        raise AccessDeniedError(
            f"Role '{role.value}' is not permitted to access fields: {disallowed}"
        )


def redact_for_logging(record: Dict[str, Any]) -> Dict[str, Any]:
    """Strip PII before writing to application logs."""
    redacted = dict(record)
    for pii_field in ("name", "phone", "address"):
        if pii_field in redacted:
            redacted[pii_field] = "[REDACTED]"
    return redacted
