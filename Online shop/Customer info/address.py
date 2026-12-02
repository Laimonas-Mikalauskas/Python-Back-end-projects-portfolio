import base64
import hashlib
import json
import os
import warnings
from dataclasses import dataclass
from typing import Optional

from cryptography.fernet import Fernet, InvalidToken
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SALT_SIZE = 16
KDF_ITERATIONS = 600_000


def derive_fernet_key(secret: str, salt: bytes, iterations: int = KDF_ITERATIONS) -> bytes:
    """Derive a URL-safe base64 Fernet key from a plain-text secret and random salt."""
    if not secret:
        raise ValueError("Secret/password must not be empty")
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        secret.encode("utf-8"),
        salt,
        iterations,
        dklen=32,
    )
    return base64.urlsafe_b64encode(dk)


def get_master_secret(env_key: str = "FERNET_KEY") -> str:
    """Retrieve the master secret from the environment or generate one for local dev."""
    raw = os.getenv(env_key, "").strip()
    if not raw:
        warnings.warn(
            f"{env_key} is not set! Generating a temporary secret; encrypted data will be lost on restart.",
            RuntimeWarning,
        )
        raw = Fernet.generate_key().decode("utf-8")
        os.environ[env_key] = raw
    return raw


@dataclass
class ShippingAddress:
    street: Optional[str] = ""
    city: Optional[str] = ""
    state: Optional[str] = ""
    zip_code: Optional[str] = ""
    country: Optional[str] = ""

    def __post_init__(self):
        self.street = (self.street or "").strip()
        self.city = (self.city or "").strip()
        self.state = (self.state or "").strip()
        self.zip_code = (self.zip_code or "").strip()
        self.country = (self.country or "").strip()

    def to_dict(self) -> dict[str, str]:
        return {
            "street": self.street,
            "city": self.city,
            "state": self.state,
            "zip_code": self.zip_code,
            "country": self.country,
        }

    def __str__(self) -> str:
        parts = [self.street, self.city, self.state, self.zip_code, self.country]
        return ", ".join(part for part in parts if part)

    def __bool__(self) -> bool:
        return any((self.street, self.city, self.state, self.zip_code, self.country))

    def is_valid(self) -> bool:
        if not all((self.street, self.city, self.state, self.zip_code, self.country)):
            return False
        return len(self.zip_code) == 5 and self.zip_code.isdigit()

    def masked(self, keep: int = 4) -> str:
        if keep < 0:
            raise ValueError("keep must be non-negative")

        def _mask(val: str) -> str:
            return val if len(val) <= keep else "*" * (len(val) - keep) + val[-keep:]

        return ", ".join(_mask(v) for v in (self.street, self.city, self.state, self.zip_code, self.country))

    def _normalized_digest(self) -> str:
        canonical = json.dumps(self.to_dict(), sort_keys=True).lower().encode("utf-8")
        return hashlib.sha256(canonical).hexdigest()

    def hash(self) -> str:
        return pwd_context.hash(self._normalized_digest())

    def verify_hash(self, hashed: str) -> bool:
        return pwd_context.verify(self._normalized_digest(), hashed)

    def encrypt(self, secret: str) -> str:
        """Derive a salted Fernet key from `secret` and return base64(salt + token)."""
        salt = os.urandom(SALT_SIZE)
        fernet = Fernet(derive_fernet_key(secret, salt))
        payload = json.dumps(self.to_dict(), separators=(",", ":")).encode("utf-8")
        token = fernet.encrypt(payload)
        return base64.urlsafe_b64encode(salt + token).decode("utf-8")

    @classmethod
    def decrypt(cls, secret: str, encrypted_address: str) -> "ShippingAddress":
        """Extract the embedded salt, re-derive the Fernet key, and decrypt."""
        try:
            raw_bytes = base64.urlsafe_b64decode(encrypted_address.encode("utf-8"))
            if len(raw_bytes) <= SALT_SIZE:
                raise ValueError("Payload too short to contain salt and token")

            salt, token = raw_bytes[:SALT_SIZE], raw_bytes[SALT_SIZE:]
            fernet = Fernet(derive_fernet_key(secret, salt))
            decrypted = fernet.decrypt(token)
            payload = json.loads(decrypted.decode("utf-8"))

            return cls(
                street=payload.get("street"),
                city=payload.get("city"),
                state=payload.get("state"),
                zip_code=payload.get("zip_code"),
                country=payload.get("country"),
            )
        except (InvalidToken, ValueError, TypeError, json.JSONDecodeError) as exc:
            raise ValueError("Decryption failed or invalid format") from exc


if __name__ == "__main__":
    secret = get_master_secret()

    address = ShippingAddress(
        street="116 Main St",
        city="Milwaukee",
        state="WI",
        zip_code="WI-00417",
        country="USA",
    )

    print("Is valid:", address.is_valid())
    print("Masked:", address.masked())

    encrypted = address.encrypt(secret)
    print("Encrypted (with embedded salt):", encrypted)

    decrypted = ShippingAddress.decrypt(secret, encrypted)
    print("Decrypted:", decrypted)

    hashed = address.hash()
    print("Hashed:", hashed)
    print("Verified:", address.verify_hash(hashed))
