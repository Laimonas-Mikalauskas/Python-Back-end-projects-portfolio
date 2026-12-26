import hashlib
import hmac
import os
import re
from typing import Optional


from cryptography.fernet import Fernet
from sqlalchemy import Column, ForeignKey, Integer, String, TypeDecorator, create_engine
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

Base = declarative_base()

DB_PATH = "customers.db"
KEY_PATH = ".fernet_key"


def get_or_create_encryption_key() -> bytes:
    """
    Use an environment variable if available; otherwise store a key on disk.
    This keeps the key stable across script runs.
    """
    env_key = os.getenv("CUSTOMER_ENCRYPTION_KEY")
    if env_key:
        return env_key.encode()

    if os.path.exists(KEY_PATH):
        with open(KEY_PATH, "rb") as f:
            return f.read().strip()

    key = Fernet.generate_key()
    with open(KEY_PATH, "wb") as f:
        f.write(key)
    return key


encryption_key = get_or_create_encryption_key()
fernet = Fernet(encryption_key)


def blind_index(value: str) -> str:
    """Deterministic HMAC-SHA256 hash for searching & enforcing uniqueness on encrypted fields."""
    normalized = value.strip().lower().encode()
    return hmac.new(encryption_key, normalized, hashlib.sha256).hexdigest()


class EncryptedString(TypeDecorator):
    """Automatically encrypts values when saving to DB and decrypts when reading."""
    impl = String
    cache_ok = True

    def process_bind_param(self, value: Optional[str], dialect) -> Optional[str]:
        if value is None:
            return None
        return fernet.encrypt(value.encode()).decode()

    def process_result_value(self, value: Optional[str], dialect) -> Optional[str]:
        if value is None:
            return None
        return fernet.decrypt(value.encode()).decode()


engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)
Session = sessionmaker(bind=engine)


# -------------------------
# Models
# -------------------------

class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(EncryptedString(255), nullable=False)
    surname = Column(EncryptedString(255), nullable=True)
    email = Column(EncryptedString(255), nullable=False)
    email_hash = Column(String(64), unique=True, index=True, nullable=False)
    phone_number = Column(EncryptedString(255), nullable=True)
    phone_number_hash = Column(String(64), unique=True, index=True, nullable=True)
    shipping_address = Column(EncryptedString(255), nullable=True)
    shipping_address_hash = Column(String(64), unique=True, index=True, nullable=True)

    identity_card = relationship(
        "IdentityCard", back_populates="customer", uselist=False, cascade="all, delete-orphan"
    )
    facebook_info = relationship(
        "FacebookInfo", back_populates="customer", cascade="all, delete-orphan"
    )
    debit_cards = relationship(
        "DebitCard", back_populates="customer", cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Customer(id={self.id}, name='{self.name}', email='{self.email}')>"


class FacebookInfo(Base):
    __tablename__ = "facebook_info"
    id = Column(Integer, primary_key=True, autoincrement=True)
    facebook_id = Column(EncryptedString(255), nullable=False)
    facebook_id_hash = Column(String(64), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("customers.id"), nullable=False)
    username = Column(EncryptedString(255), nullable=True)
    password = Column(EncryptedString(255), nullable=True)
    password_hash = Column(String(64), nullable=True)

    customer = relationship("Customer", back_populates="facebook_info")

    def __repr__(self):
        return (
            f"<FacebookInfo(id={self.id}, facebook_id='{self.facebook_id}', "
            f"customer_id={self.user_id})>"
        )


class DebitCard(Base):
    __tablename__ = "debit_cards"
    id = Column(Integer, primary_key=True, autoincrement=True)
    card_number = Column(EncryptedString(255), nullable=False)
    card_holder_name = Column(EncryptedString(255), nullable=True)
    expiration_date = Column(EncryptedString(255), nullable=False)
    cvv = Column(EncryptedString(255), nullable=False)
    
    customer = relationship("Customer", back_populates="debit_cards")

    def __repr__(self):
        return f"<DebitCard(id={self.id}, customer_id={self.customer_id})>"


class IdentityCard(Base):
    __tablename__ = "identity_cards"
    id = Column(Integer, primary_key=True, autoincrement=True)
    customer_id = Column(Integer, ForeignKey("customers.id"), unique=True, nullable=False)
    full_name = Column(EncryptedString(255), nullable=False)
    personal_code = Column(EncryptedString(255), nullable=False)
    personal_code_hash = Column(String(64), unique=True, index=True, nullable=False)
    document_number = Column(EncryptedString(255), nullable=False)
    date_of_birth = Column(EncryptedString(255), nullable=False)
    expiry_date = Column(EncryptedString(255), nullable=False)
    nationality = Column(EncryptedString(255), nullable=True)

    customer = relationship("Customer", back_populates="identity_card")

    def __repr__(self):
        return f"<IdentityCard(id={self.id}, customer_id={self.customer_id})>"

class ShippingAddress(Base):
    __tablename__ = "shipping_addresses"
    id = Column(Integer, primary_key=True, autoincrement=True)
    street = Column(EncryptedString(255), nullable=False)
    city = Column(EncryptedString(255), nullable=False)
    state = Column(EncryptedString(255), nullable=False)
    zip_code = Column(EncryptedString(20), nullable=False)
    country = Column(EncryptedString(255), nullable=False)
    customer_id = Column(Integer, ForeignKey("customers.id"), unique=True, nullable=False)

    customer = relationship("Customer", back_populates="shipping_address")

    def __repr__(self):
        return f"<ShippingAddress(id={self.id}, customer_id={self.customer_id})>"

# -------------------------
# Validation helpers
# -------------------------

def validate_customer_name(name: str) -> bool:
    return bool(name and name.strip())

def validate_customer_surname(surname: str) -> bool:
    return bool(surname and surname.strip())

def validate_email(email: str) -> bool:
    pattern = r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
    return bool(re.match(pattern, email))

def validate_phone_number(phone_number: str) -> bool:
    pattern = r"^\+?\d{7,15}$"
    return bool(re.match(pattern, phone_number))

def validate_card_number(card_number: str) -> bool:
    digits_only = re.sub(r"\D", "", card_number)
    return len(digits_only) in (13, 15, 16)

def validate_identity_card_number(document_number: str) -> bool:
    return bool(document_number and document_number.strip())



# -------------------------
# Customer CRUD
# -------------------------

def create_customer(
    session,
    name: str,
    email: str,
    phone_number: Optional[str] = None,
    shipping_address: Optional[str] = None,
):
    if not name or not email:
        raise ValueError("Name and email are required.")
    if not validate_email(email):
        raise ValueError("Invalid email format.")
    if not validate_customer_name(name):
        raise ValueError("Invalid customer name.")
    if phone_number is not None and not validate_phone_number(phone_number):
        raise ValueError("Invalid phone number format.")

    email_h = blind_index(email)
    if session.query(Customer).filter(Customer.email_hash == email_h).first():
        raise ValueError(f"Customer with email '{email}' already exists.")

    customer = Customer(
        name=name,
        email=email,
        email_hash=email_h,
        phone_number=phone_number,
        shipping_address=shipping_address,
    )
    session.add(customer)
    session.commit()
    return customer


def get_customer_by_id(session, customer_id: int):
    return session.query(Customer).filter(Customer.id == customer_id).first()


def get_customer_by_email(session, email: str):
    return session.query(Customer).filter(Customer.email_hash == blind_index(email)).first()


def get_customer_by_phone_number(session, phone_number: str):
    return (
        session.query(Customer)
        .filter(Customer.phone_number_hash == blind_index(phone_number))
        .first()
    )


def verify_customer(session, email: str) -> bool:
    return get_customer_by_email(session, email) is not None


def update_customer(
    session,
    customer_id: int,
    name: Optional[str] = None,
    email: Optional[str] = None,
    phone_number: Optional[str] = None,
    shipping_address: Optional[str] = None,
):
    customer = get_customer_by_id(session, customer_id)
    if not customer:
        return None

    if name is not None:
        customer.name = name
    if email is not None:
        if not validate_email(email):
            raise ValueError("Invalid email format.")
        customer.email = email
        customer.email_hash = blind_index(email)
    if phone_number is not None:
        customer.phone_number = phone_number
        customer.phone_number_hash = blind_index(phone_number)
    if shipping_address is not None:
        customer.shipping_address = shipping_address

    session.commit()
    return customer


def delete_customer(session, customer_id: int) -> bool:
    customer = get_customer_by_id(session, customer_id)
    if not customer:
        return False
    session.delete(customer)
    session.commit()
    return True

# Email info CRUD

def create_email_info(session, customer_id: int, email: str):
    customer = get_customer_by_id(session, customer_id)
    if not customer:
        raise ValueError(f"No customer found with ID {customer_id}.")

    if not validate_email(email):
        raise ValueError("Invalid email format.")

    email_hash = blind_index(email)
    existing = session.query(Customer).filter(Customer.email_hash == email_hash).first()
    if existing:
        raise ValueError(f"Email '{email}' is already associated with another customer.")

    customer.email = email
    customer.email_hash = email_hash
    session.commit()
    return customer

def verify_email_info(session, email: str) -> bool:
    return (
        session.query(Customer)
        .filter(Customer.email_hash == blind_index(email))
        .first()
        is not None
    )

def update_email_info(session, customer_id: int, new_email: str):
    customer = get_customer_by_id(session, customer_id)
    if not customer:
        raise ValueError(f"No customer found with ID {customer_id}.")

    if not validate_email(new_email):
        raise ValueError("Invalid email format.")

    new_email_hash = blind_index(new_email)
    existing = session.query(Customer).filter(Customer.email_hash == new_email_hash).first()
    if existing and existing.id != customer_id:
        raise ValueError(f"Email '{new_email}' is already associated with another customer.")

    customer.email = new_email
    customer.email_hash = new_email_hash
    session.commit()
    return customer

def delete_email_info(session, customer_id: int) -> bool:
    customer = get_customer_by_id(session, customer_id)
    if not customer:
        return False
    customer.email = None
    customer.email_hash = None
    session.commit()
    return True

# -------------------------
# Facebook info CRUD
# -------------------------

def create_facebook_info(
    session, customer_id: int, facebook_id: str, username: Optional[str] = None
):
    customer = get_customer_by_id(session, customer_id)
    if not customer:
        raise ValueError(f"No customer found with ID {customer_id}.")

    fb_hash = blind_index(facebook_id)
    existing = (
        session.query(FacebookInfo)
        .filter(FacebookInfo.facebook_id_hash == fb_hash)
        .first()
    )
    if existing:
        raise ValueError(f"Facebook info for ID '{facebook_id}' already exists.")

    info = FacebookInfo(
        facebook_id=facebook_id,
        facebook_id_hash=fb_hash,
        user_id=customer_id,
        username=username,
    )
    session.add(info)
    session.commit()
    return info


def verify_facebook_info(session, facebook_id: str) -> bool:
    return (
        session.query(FacebookInfo)
        .filter(FacebookInfo.facebook_id_hash == blind_index(facebook_id))
        .first()
        is not None
    )


def update_facebook_info(session, facebook_id: str, username: Optional[str] = None):
    info = (
        session.query(FacebookInfo)
        .filter(FacebookInfo.facebook_id_hash == blind_index(facebook_id))
        .first()
    )
    if not info:
        return None

    if username is not None:
        info.username = username

    session.commit()
    return info


def delete_facebook_info(session, facebook_id: str) -> bool:
    info = (
        session.query(FacebookInfo)
        .filter(FacebookInfo.facebook_id_hash == blind_index(facebook_id))
        .first()
    )
    if not info:
        return False
    session.delete(info)
    session.commit()
    return True


# -------------------------
# Debit card helpers
# -------------------------

def create_debit_card(
    session, customer_id: int, card_number: str, expiration_date: str, cvv: str
):
    customer = get_customer_by_id(session, customer_id)
    if not customer:
        raise ValueError(f"No customer found with ID {customer_id}.")

    if not validate_card_number(card_number):
        raise ValueError("Invalid card number.")

    digits_only = re.sub(r"\D", "", card_number)
    card = DebitCard(
        customer_id=customer_id,
        card_number=digits_only,
        card_number_hash=blind_index(digits_only),
        expiration_date=expiration_date,
        cvv=cvv,
    )
    session.add(card)
    session.commit()
    return card

def update_debit_card(session, card_id: int, expiration_date: Optional[str] = None, cvv: Optional[str] = None):
    card = session.query(DebitCard).filter(DebitCard.id == card_id).first()
    if not card:
        return None

    if expiration_date is not None:
        card.expiration_date = expiration_date
    if cvv is not None:
        card.cvv = cvv
    session.commit()
    return card

def delete_debit_card(session, card_id: int) -> bool:
    card = session.query(DebitCard).filter(DebitCard.id == card_id).first()
    if not card:
        return False
    session.delete(card)
    session.commit()
    return True

session = Session()

while True:
    print("\n Welcome To The Customer Data Management System")
    print("1. Create Customer")
    print("2. Get Customer by ID")
    print("3. Get Customer by Email")
    print("4. Get Customer by Phone Number")
    print("5. Update Customer")
    print("6. Delete Customer")
    print("7. Create Facebook Info")
    print("8. Update Facebook Info")
    print("9. Delete Facebook Info")
    print("10. Create Debit Card")
    print("11. Update Debit Card")
    print("12. Delete Debit Card")
    print("13. Exit")
    choice = input("Enter your choice: ")

    if choice == "1":
        name = input("Enter customer name: ")
        email = input("Enter customer email: ")
        phone_number = input("Enter customer phone number (optional): ")
        shipping_address = input("Enter customer shipping address (optional): ")
        try:
            customer = create_customer(session, name, email, phone_number, shipping_address)
            print(f"Customer created: {customer}")
        except ValueError as e:
            print(f"Error: {e}")

    elif choice == "2":
        customer_id = int(input("Enter customer ID: "))
        customer = get_customer_by_id(session, customer_id)
        if customer:
            print(f"Customer found: {customer}")
        else:
            print("Customer not found.")

    elif choice == "3":
        email = input("Enter customer email: ")
        customer = get_customer_by_email(session, email)
        if customer:
            print(f"Customer found: {customer}")
        else:
            print("Customer not found.")

    elif choice == "4":
        phone_number = input("Enter customer phone number: ")
        customer = get_customer_by_phone_number(session, phone_number)
        if customer:
            print(f"Customer found: {customer}")
        else:
            print("Customer not found.")

    elif choice == "5":
        customer_id = int(input("Enter customer ID: "))
        name = input("Enter new name (leave blank to skip): ")
        email = input("Enter new email (leave blank to skip): ")
        phone_number = input("Enter new phone number (leave blank to skip): ")
        shipping_address = input("Enter new shipping address (leave blank to skip): ")
        try:
            customer = update_customer(
                session,
                customer_id,
                name if name else None,
                email if email else None,
                phone_number if phone_number else None,
                shipping_address if shipping_address else None,
            )
            if customer:
                print(f"Customer updated: {customer}")
            else:
                print("Customer not found.")
        except ValueError as e:
            print(f"Error: {e}")

    elif choice == "5":
        customer_id = int(input("Enter customer ID: "))
        if delete_customer(session, customer_id):
            print("Customer deleted successfully.")
        else:
            print("Customer not found.")

    elif choice == "6":
        customer_id = int(input("Enter customer ID: "))
        facebook_id = input("Enter Facebook ID: ")
        username = input("Enter Facebook username (optional): ")
        try:
            fb_info = create_facebook_info(session, customer_id, facebook_id, username)
            print(f"Facebook info created: {fb_info}")
        except ValueError as e:
            print(f"Error: {e}")

    elif choice == "7":
        facebook_id = input("Enter Facebook ID: ")
        username = input("Enter new Facebook username (leave blank to skip): ")
        fb_info = update_facebook_info(session, facebook_id, username if username else None)
        if fb_info:
            print(f"Facebook info updated: {fb_info}")
        else:
            print("Facebook info not found.")

    elif choice == "8":
        facebook_id = input("Enter Facebook ID: ")
        if delete_facebook_info(session, facebook_id):
            print("Facebook info deleted successfully.")
        else:
            print("Facebook info not found.")

    elif choice == "9":
        customer_id = int(input("Enter customer ID: "))
        card_number = input("Enter card number: ")
        expiration_date = input("Enter expiration date (MM/YY): ")
        cvv = input("Enter CVV: ")
        try:
            card = create_debit_card(session, customer_id, card_number, expiration_date, cvv)
            print(f"Debit card created: {card}")
        except ValueError as e:
            print(f"Error: {e}")

    elif choice == "10":
        card_id = int(input("Enter debit card ID: "))
        expiration_date = input("Enter new expiration date (MM/YY, leave blank to skip): ")
        cvv = input("Enter new CVV (leave blank to skip): ")
        card = update_debit_card(
            session,
            card_id,
            expiration_date if expiration_date else None,
            cvv if cvv else None,
        )
        if card:
            print(f"Debit card updated: {card}")
        else:
            print("Debit card not found.")

    elif choice == "11":
        card_id = int(input("Enter debit card ID: "))
        if delete_debit_card(session, card_id):
            print("Debit card deleted successfully.")
        else:
            print("Debit card not found.")

    elif choice == "12":
        print("Exiting...")
        break
    else:
        print("Invalid choice. Please try again.")