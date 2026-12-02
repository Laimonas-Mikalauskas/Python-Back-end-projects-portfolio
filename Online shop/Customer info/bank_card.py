"""
Secure helpers for password hashing and encrypting sensitive bank info.
"""

import base64
from dataclasses import dataclass
import hashlib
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
    """
    Load a Fernet key from an environment variable.
    If not set, generates a temporary key so the script runs immediately.
    """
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


def hash_password(password: str) -> str:
    """Hash a password using bcrypt (SHA-256 pre-hashed to avoid 72-byte truncation)."""
    digest = hashlib.sha256(password.encode("utf-8")).hexdigest()
    return pwd_context.hash(digest)


def verify_password(password: str, hashed: str) -> bool:
    """Verify a plain password against a hashed password."""
    digest = hashlib.sha256(password.encode("utf-8")).hexdigest()
    return pwd_context.verify(digest, hashed)


def _mask_value(value: Optional[str], keep: int = 4) -> str:
    if not value:
        return "N/A"
    if len(value) <= keep:
        return "*" * len(value)
    return "*" * (len(value) - keep) + value[-keep:]


@dataclass
class BankInfo:
    account_number: Optional[str]
    routing_number: Optional[str]

    def mask_account_number(self) -> str:
        return _mask_value(self.account_number, keep=4)

    def mask_routing_number(self) -> str:
        return _mask_value(self.routing_number, keep=4)

    def encrypt_account_info(self, fernet: Fernet) -> Dict[str, str]:
        if not self.account_number or not self.routing_number:
            raise ValueError("Account and routing numbers must not be empty")
        try:
            enc_acc = fernet.encrypt(self.account_number.encode("utf-8")).decode("utf-8")
            enc_rt = fernet.encrypt(self.routing_number.encode("utf-8")).decode("utf-8")
            return {"account_number": enc_acc, "routing_number": enc_rt}
        except Exception as exc:
            raise CryptoError("Encryption failed") from exc

    @staticmethod
    def decrypt_account_info(encrypted_data: Dict[str, str], fernet: Fernet) -> Dict[str, str]:
        try:
            acc = fernet.decrypt(encrypted_data["account_number"].encode("utf-8")).decode("utf-8")
            rt = fernet.decrypt(encrypted_data["routing_number"].encode("utf-8")).decode("utf-8")
            return {"account_number": acc, "routing_number": rt}
        except (InvalidToken, KeyError) as exc:
            raise CryptoError("Decryption failed or invalid data") from exc


class BankCard:
    """
    BankCard stores encrypted PAN, expiration date, and optional CVV without format checks.
    """

    def __init__(
        self,
        card_number: str,
        expiration_date: str,
        fernet: Fernet,
        cvv: Optional[str] = None,
    ):
        if not card_number:
            raise ValueError("card_number must not be empty")

        self._fernet = fernet
        self.last4 = card_number[-4:]
        self._pan_length = len(card_number)

        try:
            self.card_number_enc = fernet.encrypt(card_number.encode("utf-8")).decode("utf-8")
            self.expiration_date_enc = fernet.encrypt(expiration_date.encode("utf-8")).decode("utf-8")
            self.cvv_enc = fernet.encrypt(cvv.encode("utf-8")).decode("utf-8") if cvv else None
        except Exception as exc:
            raise CryptoError("Encryption failed") from exc

    def get_masked_pan(self) -> str:
        return _mask_value("*" * self._pan_length + self.last4, keep=4)[-self._pan_length:]

    def verify_card_last4(self, last4: str) -> bool:
        return bool(last4 and self.last4 == last4)

    def decrypt_pan(self, auditor: Optional[Callable[[str], None]] = None) -> str:
        try:
            pan = self._fernet.decrypt(self.card_number_enc.encode("utf-8")).decode("utf-8")
            if auditor:
                try:
                    auditor("pan_revealed")
                except Exception:
                    pass
            return pan
        except InvalidToken as exc:
            raise CryptoError("Decryption failed") from exc

    def decrypt_cvv(self, auditor: Optional[Callable[[str], None]] = None) -> Optional[str]:
        if not self.cvv_enc:
            return None
        try:
            c = self._fernet.decrypt(self.cvv_enc.encode("utf-8")).decode("utf-8")
            if auditor:
                try:
                    auditor("cvv_revealed")
                except Exception:
                    pass
            return c
        except InvalidToken as exc:
            raise CryptoError("Decryption failed") from exc


if __name__ == "__main__":
    # 1. Initialize Fernet (either from env or via password derivation)
    fernet = load_fernet_from_env()

    # 2. Password Hashing Demo
    pw_hash = hash_password("MySecretPassword123")
    print("=== PASSWORD HASHING ===")
    print("Hashed password:", pw_hash)
    print("Password verified:", verify_password("MySecretPassword123", pw_hash))

    # 3. BankInfo Demo (works with any string/IBAN/number without validation)
    bank = BankInfo(account_number="US774110004461889", routing_number="HABALT22")
    encrypted_bank = bank.encrypt_account_info(fernet)
    decrypted_bank = BankInfo.decrypt_account_info(encrypted_bank, fernet)

    print("\n=== BANK INFO ===")
    print("Masked Account:", bank.mask_account_number())
    print("Masked Routing:", bank.mask_routing_number())
    print("Encrypted Bank Info:", encrypted_bank)
    print("Decrypted Bank Info:", decrypted_bank)

    # 4. BankCard Demo (works with any card string, no Luhn check)
    card = BankCard(
        card_number="1234-5678-9012-3456",
        expiration_date="12/28",
        fernet=fernet,
        cvv="999",
    )

    print("\n=== BANK CARD ===")
    print("Masked PAN:", card.get_masked_pan())
    print("Last 4 matches '3456':", card.verify_card_last4("3456"))
    print("Encrypted PAN:", card.card_number_enc)
    print("Encrypted Exp:", card.expiration_date_enc)
    print("Decrypted PAN:", card.decrypt_pan(auditor=lambda msg: print(f"[AUDIT] {msg}")))
    print("Decrypted CVV:", card.decrypt_cvv(auditor=lambda msg: print(f"[AUDIT] {msg}")))
