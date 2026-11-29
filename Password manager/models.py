import os
import re
import time
import secrets
from getpass import getpass
from datetime import datetime

from cryptography.fernet import Fernet, InvalidToken
from sqlalchemy import Column, Integer, String, create_engine, ForeignKey, Boolean
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from passlib.hash import pbkdf2_sha256


# =====================================================================
# 1. KEY MANAGEMENT & DATABASE INITIALIZATION
# =====================================================================

def load_or_create_fernet_key(key_file: str = "secret.key") -> bytes:
    """
    Loads the Fernet key from FERNET_KEY env var or a local key file.
    Creates and saves a new key file with 0600 permissions if none exists.
    """
    env_key = os.environ.get("FERNET_KEY")
    if env_key:
        return env_key.encode("utf-8")

    if os.path.exists(key_file):
        with open(key_file, "rb") as f:
            return f.read().strip()

    new_key = Fernet.generate_key()
    with open(key_file, "wb") as f:
        f.write(new_key)
    try:
        os.chmod(key_file, 0o600)
    except OSError:
        pass
    return new_key


FERNET_KEY = load_or_create_fernet_key()
cipher_suite = Fernet(FERNET_KEY)

engine = create_engine("sqlite:///password_manager.db", echo=False)
Base = declarative_base()
SessionLocal = sessionmaker(bind=engine)


# =====================================================================
# 2. DATABASE MODELS
# =====================================================================

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(String, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    password_entries = relationship("PasswordEntry", back_populates="user", cascade="all, delete-orphan")
    security_questions = relationship("SecurityQuestion", back_populates="user", cascade="all, delete-orphan")
    password_history = relationship("PasswordHistory", back_populates="user", cascade="all, delete-orphan")
    session_tokens = relationship("SessionToken", back_populates="user", cascade="all, delete-orphan")
    two_factor_auth = relationship("TwoFactorAuth", back_populates="user", cascade="all, delete-orphan")
    password_reset_tokens = relationship("PasswordResetToken", back_populates="user", cascade="all, delete-orphan")
    password_strength = relationship("PasswordStrength", back_populates="user", cascade="all, delete-orphan")

    @staticmethod
    def hash_password(password: str) -> str:
        return pbkdf2_sha256.hash(password)

    def verify_password(self, password: str) -> bool:
        return pbkdf2_sha256.verify(password, self.hashed_password)


class PasswordEntry(Base):
    __tablename__ = "password_entries"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    service_name = Column(String, nullable=False)
    username = Column(String, nullable=False)
    encrypted_password = Column(String, nullable=False)
    created_at = Column(String, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    user = relationship("User", back_populates="password_entries")

    @staticmethod
    def encrypt_password(password: str) -> str:
        return cipher_suite.encrypt(password.encode("utf-8")).decode("utf-8")

    def decrypt_password(self) -> str:
        try:
            return cipher_suite.decrypt(self.encrypted_password.encode("utf-8")).decode("utf-8")
        except InvalidToken as exc:
            raise ValueError("Decryption failed: invalid key or corrupted ciphertext.") from exc


class SecurityQuestion(Base):
    __tablename__ = "security_questions"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    question = Column(String, nullable=False)
    answer_hash = Column(String, nullable=False)
    created_at = Column(String, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    user = relationship("User", back_populates="security_questions")

    @staticmethod
    def hash_answer(answer: str) -> str:
        normalized = answer.strip().lower()
        return pbkdf2_sha256.hash(normalized)

    def verify_answer(self, answer: str) -> bool:
        normalized = answer.strip().lower()
        return pbkdf2_sha256.verify(normalized, self.answer_hash)


class PasswordHistory(Base):
    __tablename__ = "password_history"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(String, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    user = relationship("User", back_populates="password_history")


class PasswordPolicy(Base):
    __tablename__ = "password_policies"

    id = Column(Integer, primary_key=True)
    min_length = Column(Integer, nullable=False, default=8)
    require_uppercase = Column(Boolean, nullable=False, default=True)
    require_lowercase = Column(Boolean, nullable=False, default=True)
    require_numbers = Column(Boolean, nullable=False, default=True)
    require_special_characters = Column(Boolean, nullable=False, default=True)


class SessionToken(Base):
    __tablename__ = "session_tokens"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token = Column(String, nullable=False, unique=True)
    expires_at = Column(Integer, nullable=False)
    created_at = Column(String, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    user = relationship("User", back_populates="session_tokens")


class TwoFactorAuth(Base):
    __tablename__ = "two_factor_auth"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    secret_key = Column(String, nullable=False)
    created_at = Column(String, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    user = relationship("User", back_populates="two_factor_auth")


class PasswordResetToken(Base):
    __tablename__ = "password_reset_tokens"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    token = Column(String, nullable=False, unique=True)
    expires_at = Column(Integer, nullable=False)
    created_at = Column(String, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    user = relationship("User", back_populates="password_reset_tokens")


class PasswordStrength(Base):
    __tablename__ = "password_strength"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    strength_score = Column(Integer, nullable=False)
    created_at = Column(String, default=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

    user = relationship("User", back_populates="password_strength")


Base.metadata.create_all(bind=engine)


# =====================================================================
# 3. TERMINAL OUTPUT & POLICY HELPERS
# =====================================================================

def tabulate(rows, headers, tablefmt="grid"):
    """Format rows as a simple grid without requiring an external package."""
    rows = [[str(value) for value in row] for row in rows]
    headers = [str(value) for value in headers]
    widths = [len(header) for header in headers]
    for row in rows:
        for index, value in enumerate(row):
            widths[index] = max(widths[index], len(value))

    def format_row(row):
        cells = [value.ljust(widths[index]) for index, value in enumerate(row)]
        return "| " + " | ".join(cells) + " |"

    border = "+-" + "-+-".join("-" * width for width in widths) + "-+"
    return "\n".join(
        [border, format_row(headers), border]
        + [format_row(row) for row in rows]
        + [border]
    )


def print_header(title: str):
    print("\n" + "=" * 70)
    print(f"  {title.center(66)}")
    print("=" * 70)


def print_success(message: str):
    print(f"[OK] {message}")


def print_error(message: str):
    print(f"[ERROR] {message}")


def print_info(message: str):
    print(f"[INFO] {message}")


def print_separator():
    print("-" * 70)


def print_users_table(users):
    if not users:
        print_error("No users found.")
        return

    data = [
        [user.id, user.username, user.created_at, len(user.password_entries)]
        for user in users
    ]
    headers = ["ID", "Username", "Created At", "Password Entries"]
    print("\n" + tabulate(data, headers=headers, tablefmt="grid"))


def print_password_entries_table(entries):
    if not entries:
        print_error("No password entries found.")
        return

    data = [
        [entry.id, entry.service_name, entry.username, entry.created_at, "********"]
        for entry in entries
    ]
    headers = ["ID", "Service", "Username", "Created At", "Password"]
    print("\n" + tabulate(data, headers=headers, tablefmt="grid"))


def get_or_create_policy(session) -> PasswordPolicy:
    policy = session.query(PasswordPolicy).first()
    if not policy:
        policy = PasswordPolicy()
        session.add(policy)
        session.commit()
    return policy


def validate_password_policy(session, password: str) -> tuple[bool, str]:
    policy = get_or_create_policy(session)
    if len(password) < policy.min_length:
        return False, f"Password must be at least {policy.min_length} characters long."
    if policy.require_uppercase and not re.search(r"[A-Z]", password):
        return False, "Password must include at least one uppercase letter."
    if policy.require_lowercase and not re.search(r"[a-z]", password):
        return False, "Password must include at least one lowercase letter."
    if policy.require_numbers and not re.search(r"\d", password):
        return False, "Password must include at least one number."
    if policy.require_special_characters and not re.search(r"[^A-Za-z0-9]", password):
        return False, "Password must include at least one special character."
    return True, "Password meets the policy requirements."


def password_strength_score(password: str) -> int:
    score = 0
    if len(password) >= 8:
        score += 1
    if len(password) >= 12:
        score += 1
    if re.search(r"[A-Z]", password):
        score += 1
    if re.search(r"[a-z]", password):
        score += 1
    if re.search(r"\d", password):
        score += 1
    if re.search(r"[^A-Za-z0-9]", password):
        score += 1
    return score


# =====================================================================
# 4. USER MANAGEMENT
# =====================================================================

def create_user(username: str, password: str):
    session = SessionLocal()
    try:
        username = username.strip()
        if not username:
            print_error("Username cannot be empty.")
            return
        if session.query(User).filter_by(username=username).first():
            print_error("Username already exists.")
            return

        valid, message = validate_password_policy(session, password)
        if not valid:
            print_error(message)
            return

        user = User(username=username, hashed_password=User.hash_password(password))
        session.add(user)
        session.commit()
        print_success("User registered successfully.")
    except Exception as exc:
        session.rollback()
        print_error(f"Failed to register user: {exc}")
    finally:
        session.close()


def authenticate_user(username: str, password: str):
    session = SessionLocal()
    try:
        user = session.query(User).filter_by(username=username.strip()).first()
        if user and user.verify_password(password):
            print_success("Login successful.")
            return user.id
        print_error("Invalid username or password.")
        return None
    except Exception as exc:
        print_error(f"Authentication failed: {exc}")
        return None
    finally:
        session.close()


def view_all_users():
    session = SessionLocal()
    try:
        users = session.query(User).order_by(User.id).all()
        print_users_table(users)
    except Exception as exc:
        print_error(f"Failed to retrieve users: {exc}")
    finally:
        session.close()


def view_user(user_id: int):
    session = SessionLocal()
    try:
        user = session.query(User).filter_by(id=user_id).first()
        if not user:
            print_error("User not found.")
            return
        print_header("MY PROFILE")
        print(tabulate(
            [[user.id, user.username, user.created_at, len(user.password_entries)]],
            headers=["ID", "Username", "Created At", "Password Entries"],
        ))
    except Exception as exc:
        print_error(f"Failed to retrieve profile: {exc}")
    finally:
        session.close()


def update_user(user_id: int, new_password: str):
    session = SessionLocal()
    try:
        user = session.query(User).filter_by(id=user_id).first()
        if not user:
            print_error("User not found.")
            return

        valid, message = validate_password_policy(session, new_password)
        if not valid:
            print_error(message)
            return

        user.hashed_password = User.hash_password(new_password)
        session.add(PasswordHistory(user_id=user_id, hashed_password=user.hashed_password))
        session.add(PasswordStrength(user_id=user_id, strength_score=password_strength_score(new_password)))
        session.commit()
        print_success("Password updated successfully.")
    except Exception as exc:
        session.rollback()
        print_error(f"Failed to update password: {exc}")
    finally:
        session.close()


# =====================================================================
# 5. PASSWORD ENTRY MANAGEMENT
# =====================================================================

def add_password_entry(user_id: int, service_name: str, username: str, password: str):
    session = SessionLocal()
    try:
        if not service_name.strip() or not username.strip() or not password:
            print_error("Service, username, and password cannot be empty.")
            return
        entry = PasswordEntry(
            user_id=user_id,
            service_name=service_name.strip(),
            username=username.strip(),
            encrypted_password=PasswordEntry.encrypt_password(password),
        )
        session.add(entry)
        session.commit()
        print_success("Password entry added successfully.")
    except Exception as exc:
        session.rollback()
        print_error(f"Failed to add password entry: {exc}")
    finally:
        session.close()


def view_password_entries(user_id: int):
    session = SessionLocal()
    try:
        entries = session.query(PasswordEntry).filter_by(user_id=user_id).order_by(PasswordEntry.id).all()
        print_password_entries_table(entries)
    except Exception as exc:
        print_error(f"Failed to retrieve password entries: {exc}")
    finally:
        session.close()


def decrypt_password_entry(entry_id: int, user_id: int):
    session = SessionLocal()
    try:
        entry = session.query(PasswordEntry).filter_by(id=entry_id, user_id=user_id).first()
        if not entry:
            print_error("Password entry not found.")
            return
        print_header("DECRYPTED PASSWORD")
        print(f"Service: {entry.service_name}")
        print(f"Username: {entry.username}")
        print(f"Password: {entry.decrypt_password()}")
    except Exception as exc:
        print_error(f"Failed to decrypt password entry: {exc}")
    finally:
        session.close()


def update_password_entry(entry_id: int, user_id: int, service_name=None, username=None, password=None):
    session = SessionLocal()
    try:
        entry = session.query(PasswordEntry).filter_by(id=entry_id, user_id=user_id).first()
        if not entry:
            print_error("Password entry not found.")
            return
        if service_name:
            entry.service_name = service_name.strip()
        if username:
            entry.username = username.strip()
        if password:
            entry.encrypted_password = PasswordEntry.encrypt_password(password)
        session.commit()
        print_success("Password entry updated successfully.")
    except Exception as exc:
        session.rollback()
        print_error(f"Failed to update password entry: {exc}")
    finally:
        session.close()


def delete_password_entry(entry_id: int, user_id: int):
    session = SessionLocal()
    try:
        entry = session.query(PasswordEntry).filter_by(id=entry_id, user_id=user_id).first()
        if not entry:
            print_error("Password entry not found.")
            return
        session.delete(entry)
        session.commit()
        print_success("Password entry deleted successfully.")
    except Exception as exc:
        session.rollback()
        print_error(f"Failed to delete password entry: {exc}")
    finally:
        session.close()


# =====================================================================
# 6. SECURITY QUESTIONS
# =====================================================================

def add_security_question(user_id: int, question: str, answer: str):
    session = SessionLocal()
    try:
        if not question.strip() or not answer.strip():
            print_error("Security question and answer cannot be empty.")
            return
        security_question = SecurityQuestion(
            user_id=user_id,
            question=question.strip(),
            answer_hash=SecurityQuestion.hash_answer(answer),
        )
        session.add(security_question)
        session.commit()
        print_success("Security question added successfully.")
    except Exception as exc:
        session.rollback()
        print_error(f"Failed to add security question: {exc}")
    finally:
        session.close()

def view_security_questions(user_id: int):
    """View all security questions for a user."""
    session = SessionLocal()
    try:
        questions = session.query(SecurityQuestion).filter_by(user_id=user_id).all()
        if not questions:
            print_error("No security questions found.")
            return

        data = [[q.id, q.question, q.created_at] for q in questions]
        print_header("SECURITY QUESTIONS")
        print("\n" + tabulate(data, headers=["ID", "Question", "Created At"]))
    except Exception as e:
        print_error(f"Failed to retrieve security questions: {e}")
    finally:
        session.close()


def reset_password_via_security_question(username: str, answer: str, new_password: str):
    """Verify a security question answer and reset the user's password."""
    session = SessionLocal()
    try:
        user = session.query(User).filter_by(username=username.strip()).first()
        if not user or not user.security_questions:
            print_error("User not found or no security questions set.")
            return

        question_obj = user.security_questions[0]
        if not question_obj.verify_answer(answer):
            print_error("Incorrect security answer.")
            return

        update_user(user.id, new_password=new_password)
    finally:
        session.close()


# =====================================================================
# 7. INTERACTIVE CLI MENU
# =====================================================================

def main_menu():
    current_user_id = None

    while True:
        print_header("SECURE PASSWORD MANAGER")
        if current_user_id is None:
            print("1. Register New User")
            print("2. Login")
            print("3. View All Users")
            print("4. Reset Password via Security Question")
            print("0. Exit")
            print_separator()
            choice = input("Select an option: ").strip()

            if choice == "1":
                uname = input("Username: ")
                pwd = getpass("Master Password: ")
                create_user(uname, pwd)
            elif choice == "2":
                uname = input("Username: ")
                pwd = getpass("Master Password: ")
                current_user_id = authenticate_user(uname, pwd)
            elif choice == "3":
                view_all_users()
            elif choice == "4":
                uname = input("Username: ")
                ans = getpass("Security Question Answer: ")
                new_pwd = getpass("New Master Password: ")
                reset_password_via_security_question(uname, ans, new_pwd)
            elif choice == "0":
                print_info("Goodbye!")
                break
            else:
                print_error("Invalid option.")
        else:
            print("1. Add Password Entry")
            print("2. View My Password Entries")
            print("3. Decrypt Password Entry")
            print("4. Update Password Entry")
            print("5. Delete Password Entry")
            print("6. Add Security Question")
            print("7. View Security Questions")
            print("8. View My Profile")
            print("9. Logout")
            print("0. Exit")
            print_separator()
            choice = input("Select an option: ").strip()

            if choice == "1":
                service = input("Service Name (e.g., GitHub): ")
                s_user = input("Service Username/Email: ")
                s_pwd = getpass("Service Password: ")
                add_password_entry(current_user_id, service, s_user, s_pwd)
            elif choice == "2":
                view_password_entries(current_user_id)
            elif choice == "3":
                try:
                    entry_id = int(input("Entry ID to decrypt: "))
                    decrypt_password_entry(entry_id, current_user_id)
                except ValueError:
                    print_error("Please enter a valid numeric ID.")
            elif choice == "4":
                try:
                    entry_id = int(input("Entry ID to update: "))
                    service = input("New Service Name (leave blank to skip): ") or None
                    s_user = input("New Username (leave blank to skip): ") or None
                    s_pwd = getpass("New Password (leave blank to skip): ") or None
                    update_password_entry(entry_id, current_user_id, service, s_user, s_pwd)
                except ValueError:
                    print_error("Please enter a valid numeric ID.")
            elif choice == "5":
                try:
                    entry_id = int(input("Entry ID to delete: "))
                    delete_password_entry(entry_id, current_user_id)
                except ValueError:
                    print_error("Please enter a valid numeric ID.")
            elif choice == "6":
                q = input("Security Question: ")
                a = getpass("Answer: ")
                add_security_question(current_user_id, q, a)
            elif choice == "7":
                view_security_questions(current_user_id)
            elif choice == "8":
                view_user(current_user_id)
            elif choice == "9":
                current_user_id = None
                print_info("Logged out.")
            elif choice == "0":
                print_info("Goodbye!")
                break
            else:
                print_error("Invalid option.")


if __name__ == "__main__":
    main_menu()
