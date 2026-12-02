"""
Secure helpers for hashing and encrypting sensitive Identity Card information.
"""

import base64
from dataclasses import dataclass
import hashlib
import json
import os
from typing import Optional, Dict, Callable

from cryptography.fernet import Fernet, InvalidToken
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class CryptoError(Exception):
    """Raised for cryptographic-related errors (invalid key, invalid token, etc.)."""


def derive_fernet_from_password(password: str, salt: bytes, iterations: int = 600_000) -> Fernet:
    """Derive a Fernet instance from a plain-text password and cryptographic salt."""
    if not password:
        raise CryptoError("Password must not be empty")
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations, dklen=32)
    return Fernet(base64.urlsafe_b64encode(dk))


def load_fernet_from_env(env_key: str = "FERNET_KEY") -> Fernet:
    """Load a Fernet key from environment or generate a temporary one for local runs."""
    raw = os.getenv(env_key)
    if not raw:
        key = Fernet.generate_key()
        os.environ[env_key] = key.decode("utf-8")
        return Fernet(key)
    try:
        key = raw.encode("utf-8") if isinstance(raw, str) else raw
        return Fernet(key)
    except Exception as exc:
        raise CryptoError("Invalid Fernet key") from exc


def _mask_value(value: Optional[str], keep: int = 4) -> str:
    if not value:
        return "N/A"
    if len(value) <= keep:
        return "*" * len(value)
    return "*" * (len(value) - keep) + value[-keep:]


@dataclass
class IdentityCard:
    full_name: str
    personal_code: str
    document_number: str
    date_of_birth: str
    expiry_date: str
    nationality: str = ""

    def mask_personal_code(self) -> str:
        return _mask_value(self.personal_code, keep=4)

    def mask_document_number(self) -> str:
        return _mask_value(self.document_number, keep=3)

    def hash_personal_code(self) -> str:
        """
        One-way bcrypt hash of the normalized personal code for secure database lookups
        without decrypting stored records.
        """
        normalized = self.personal_code.strip().upper().encode("utf-8")
        digest = hashlib.sha256(normalized).hexdigest()
        return pwd_context.hash(digest)

    def verify_personal_code(self, hashed_code: str) -> bool:
        """Verify whether this card's personal code matches a stored bcrypt hash."""
        normalized = self.personal_code.strip().upper().encode("utf-8")
        digest = hashlib.sha256(normalized).hexdigest()
        return pwd_context.verify(digest, hashed_code)

    def encrypt(self, fernet: Fernet) -> Dict[str, str]:
        """Encrypt all identity card fields into a dictionary of ciphertext strings."""
        try:
            payload = {
                "full_name": self.full_name,
                "personal_code": self.personal_code,
                "document_number": self.document_number,
                "date_of_birth": self.date_of_birth,
                "expiry_date": self.expiry_date,
                "nationality": self.nationality,
            }
            encrypted_blob = fernet.encrypt(
                json.dumps(payload, separators=(",", ":")).encode("utf-8")
            ).decode("utf-8")

            return {
                "masked_personal_code": self.mask_personal_code(),
                "masked_document_number": self.mask_document_number(),
                "personal_code_hash": self.hash_personal_code(),
                "encrypted_payload": encrypted_blob,
            }
        except Exception as exc:
            raise CryptoError("Identity card encryption failed") from exc

    @classmethod
    def decrypt(
        cls,
        encrypted_payload: str,
        fernet: Fernet,
        auditor: Optional[Callable[[str], None]] = None,
    ) -> "IdentityCard":
        """Decrypt the encrypted payload back into an IdentityCard object."""
        try:
            decrypted = fernet.decrypt(encrypted_payload.encode("utf-8")).decode("utf-8")
            data = json.loads(decrypted)

            if auditor:
                try:
                    auditor("identity_card_decrypted")
                except Exception:
                    pass

            return cls(
                full_name=data["full_name"],
                personal_code=data["personal_code"],
                document_number=data["document_number"],
                date_of_birth=data["date_of_birth"],
                expiry_date=data["expiry_date"],
                nationality=data.get("nationality", ""),
            )
        except (InvalidToken, KeyError, json.JSONDecodeError) as exc:
            raise CryptoError("Identity card decryption failed or invalid data") from exc


if __name__ == "__main__":
    # Derive key from a master password + salt (or use load_fernet_from_env())
    salt = os.urandom(16)
    fernet = derive_fernet_from_password("StrongMasterPassphrase!", salt)

    id_card = IdentityCard(
        full_name="Peter Morrison",
        personal_code="39001010000",
        document_number="12345678",
        date_of_birth="1990-01-01",
        expiry_date="2031-05-15",
        nationality="GB",
    )

    print("=== IDENTITY CARD MASKING ===")
    print("Masked Personal Code:", id_card.mask_personal_code())
    print("Masked Document No.: ", id_card.mask_document_number())

    print("\n=== ENCRYPTED RECORD (SAFE FOR DB STORAGE) ===")
    record = id_card.encrypt(fernet)
    print(json.dumps(record, indent=2))

    print("\n=== HASH VERIFICATION ===")
    is_match = id_card.verify_personal_code(record["personal_code_hash"])
    print("Personal code hash matches:", is_match)

    print("\n=== DECRYPTED RECORD ===")
    restored = IdentityCard.decrypt(
        record["encrypted_payload"],
        fernet,
        auditor=lambda event: print(f"[AUDIT] {event}"),
    )
    print("Restored IdentityCard:", restored)


