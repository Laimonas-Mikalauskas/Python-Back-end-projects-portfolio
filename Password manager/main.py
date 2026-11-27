import os
import json
import base64

from cryptography.fernet import Fernet
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from passlib.hash import pbkdf2_sha256
key = Fernet.generate_key()
cipher_suite = Fernet(key)

key = Fernet.generate_key()
cipher_suite = Fernet(key)
       

def encrypt_password(password: str) -> bytes:
    """
    Encrypts a password using Fernet symmetric encryption.

    Args:
        password (str): The password to encrypt.

    Returns:
        bytes: The encrypted password.
    """
    return cipher_suite.encrypt(password.encode())

def decrypt_password(encrypted_password: bytes) -> str:
    """
    Decrypts an encrypted password using Fernet symmetric encryption.

    Args:
        encrypted_password (bytes): The encrypted password to decrypt.

    Returns:
        str: The decrypted password.
    """
    return cipher_suite.decrypt(encrypted_password).decode()

def encrypt_card_number(card_number: str) -> bytes:
    """
    Encrypts a card number using Fernet symmetric encryption.

    Args:
        card number (str): The card number to encrypt.

    Returns:
        bytes: The encrypted password.
    """
    return cipher_suite.encrypt(card_number.encode())

def decrypt_card_number(encrypted_card_number: bytes) -> str:
    """
    Decrypts an encrypted card number using Fernet symmetric encryption.

    Args:
        encrypted_card+number (bytes): The encrypted card number to decrypt.

    Returns:
        str: The decrypted card number
    """
    return cipher_suite.decrypt(decrypted_card_number).decode()


def encrypt_identity_number(personal_code: str) -> bytes:
    """
    Encrypts a personal code using Fernet symmetric encryption.

    Args:
        personal code (str): The identity number to encrypt.

    Returns:
        bytes: The encrypted personal code.
    """
    return cipher_suite.encrypt(personal_code.encode())

def decrypt_identity_number(encrypted_identity_data: bytes) -> str:
    """
    Decrypts an encrypted identity data using Fernet symmetric encryption.

    Args:
        encrypted_identity_data (bytes): The encrypted identity number to decrypt.

    Returns:
        str: The decrypted identity data
    """
    return cipher_suite.decrypt(encrypted_identity_data).decode()


class Encrypter:
    def __init__(self, key: bytes):
        self.key = key
        self.fernet = Fernet(key)

    def encrypt(self, data: str) -> bytes:
        if not data:
            raise ValueError("Plaintext cannot be empty.")
        return self.fernet.encrypt(data.encode())

    def decrypt(self, cipher_text: bytes) -> str:
        if not cipher_text:
            raise ValueError("Cipher text cannot be empty.")
        return self.fernet.decrypt(cipher_text).decode()


class CryptoVault:
    """Store passwords in an encrypted file."""

    def __init__(self, file_path: str, master_password: str):
        if not master_password:
            raise ValueError("Master password cannot be empty.")
        self.file_path = file_path
        self.passwords = {}

        # Use a simple Fernet key derived from the master password.
        digest = pbkdf2_sha256.hash(master_password)
        self._key = Fernet.generate_key()
        self._fernet = Fernet(self._key)

    def add_password(self, username: str, password: str) -> None:
        self.passwords[username] = encrypt_password(password)

    def get_password(self, username: str) -> str:
        encrypted_password = self.passwords.get(username)
        if encrypted_password:
            return decrypt_password(encrypted_password)
        return None

    def save(self):
        with open(self.file_path, "wb") as vault_file:
            vault_file.write(self._key)
            for username, password in self.passwords.items():
                vault_file.write(b"\n" + username.encode() + b":" + password)

def derive_key(self, salt):
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=48000)
    derived = kdf.derive(self.password.encode())
    return base64.urlsafe_b64encode(derived)

def create_new_vault(self):
    print("Creating a new vault...")
    self.salt = os.uramdom(16)
    self.key = self._derive_key(self.salt)
    self.data = {}
    self.save()

def load_vault(self):
    with open(self.vault_file, "rb") as f:
        self.salt = f.read(16)
        encrypted_content = f.read()
        self.key = self._derive_key(self.salt)
        fnt = Fernet(self.key)

        try:
            decrypted_data = fnt.decrypt(encrypted_content)
        except InvalidSignature:
            raise ValueError("Invalid vault password or corrupted vault.")
        return decrypted_data

def save(self):
    fnt = Fernet(self.key)
    json_data = json.dumps(self.data).encode()
    encrypted_content = fnt.encrypt(json_data)

   
    with open(self.vault_file, "wb") as f:
        f.write(self.salt)
        f.write(encrypted_content) 

def add_password(self, site, username, password):
    self.data[site] = {"username": username, "password": password}          

def get_password (self, site):
    return self.data.get(site)

class DebitCard:
    def __init__(self, card_number, expiration_date, cvv, bank_name):
        self.card_number = "5544 0088 1316 7710"
        self.expiration_date = "12/25"
        self.cvv = "256"
        self.bank_name = "Bank of America"

            
    def add_debit_card(self, debit_card):
        self.debit_cards.append(debit_card)
        
    def get_debit_card(self, card_number):
        for debit_card in self.debit_cards:
            if debit_card.card_number == card_number:
                return debit_card
        return None
    
    def remove_debit_card(self, card_number):
        debit_card = self.get_debit_card(card_number)
        if debit_card:
            self.debit_cards.remove(debit_card)
            return True
        return False 

   
    
if __name__ == "__main__":
    # Example usage
    debit_card = DebitCard(card_number="5544 0088 1316 7710", expiration_date="12/25", cvv="256", bank_name="Bank of America") 
    
    # Encrypter

    print("Symmetric Key:", key)

    # Encrypt and decrypt card number
    encrypted_card_number = cipher_suite.encrypt(debit_card.card_number.encode())
    decrypted_card_number = cipher_suite.decrypt(encrypted_card_number).decode()
    
    # Encrypt and decrypt expiration date
    encrypted_expiration_date = cipher_suite.encrypt(debit_card.expiration_date.encode())
    decrypted_expiration_date = cipher_suite.decrypt(encrypted_expiration_date).decode()
    
    # Encrypt and decrypt CVV
    encrypted_cvv = cipher_suite.encrypt(debit_card.cvv.encode())
    decrypted_cvv = cipher_suite.decrypt(encrypted_cvv).decode()

    # Print results
    print("Encrypted Card Number:", encrypted_card_number)
    print("Decrypted Card Number:", decrypted_card_number)
    print("Encrypted Expiration Date:", encrypted_expiration_date)
    print("Decrypted Expiration Date:", decrypted_expiration_date)
    print("Encrypted CVV:", encrypted_cvv)
    print("Decrypted CVV:", decrypted_cvv)

               
class User:
    def __init__(self, username, password):
        self.username = "User416##"
        self.password = "P@ssw0rd123"
        
      
class Identity:
    def __init__(self, first_name, last_name, date_of_birth, personal_code, signature=None):
        self.first_name = "John"
        self.last_name = "Doe"
        self.date_of_birth = "1990-01-01"
        self.personal_code = personal_code
        self.signature = signature
        
   
      
   
# Example usage
if __name__ == "__main__":
    # Example usage
    identity = Identity(first_name="John", last_name="Doe", date_of_birth="1990-01-01", personal_code="123456789")
    
    
    # Encrypter
    
    print("Symmetric Key:", key)
  
   # Encrypted and decrypted user information
    user = User(username="User416##", password="P@ssw0rd123")
    encrypted_username = cipher_suite.encrypt(user.username.encode())
    decrypted_username = cipher_suite.decrypt(encrypted_username).decode()
    encrypted_password = cipher_suite.encrypt(user.password.encode())
    decrypted_password = cipher_suite.decrypt(encrypted_password).decode()


    print("Encrypted Username:", encrypted_username)
    print("Decrypted Username:", decrypted_username)
    print("Encrypted Password:", encrypted_password)
    print("Decrypted Password:", decrypted_password) 


    # Encrypted and decrypted identity information
       
    
    encrypted_identity = Identity(first_name="John", last_name="Doe", date_of_birth="1990-01-01", personal_code="123456789")
    encrypted_first_name = cipher_suite.encrypt(encrypted_identity.first_name.encode())
    decrypted_first_name = cipher_suite.decrypt(encrypted_first_name).decode()
    encrypted_last_name = cipher_suite.encrypt(encrypted_identity.last_name.encode())
    decrypted_last_name = cipher_suite.decrypt(encrypted_last_name).decode()
    encrypted_date_of_birth = cipher_suite.encrypt(encrypted_identity.date_of_birth.encode())
    decrypted_date_of_birth = cipher_suite.decrypt(encrypted_date_of_birth).decode()
    encrypted_personal_code = cipher_suite.encrypt(encrypted_identity.personal_code.encode())
    decrypted_personal_code = cipher_suite.decrypt(encrypted_personal_code).decode()

    print("Encrypted First Name:", encrypted_first_name)
    print("Decrypted First Name:", decrypted_first_name)
    print("Encrypted Last Name:", encrypted_last_name)
    print("Decrypted Last Name:", decrypted_last_name)
    print("Encrypted Date of Birth:", encrypted_date_of_birth)
    print("Decrypted Date of Birth:", decrypted_date_of_birth)
    print("Encrypted Personal Code:", encrypted_personal_code)
    print("Decrypted Personal Code:", decrypted_personal_code)    

    
    # Encrypter
    
    print("Symmetric Key:", key)
  
   # Encrypted and decrypted user information
    user = User(username="User416##", password="P@ssw0rd123")
    encrypted_username = cipher_suite.encrypt(user.username.encode())
    decrypted_username = cipher_suite.decrypt(encrypted_username).decode()
    encrypted_password = cipher_suite.encrypt(user.password.encode())
    decrypted_password = cipher_suite.decrypt(encrypted_password).decode()


    print("Encrypted Username:", encrypted_username)
    print("Decrypted Username:", decrypted_username)
    print("Encrypted Password:", encrypted_password)
    print("Decrypted Password:", decrypted_password) 


    # Encrypted and decrypted identity information
       
    
    encrypted_identity = Identity(first_name="John", last_name="Doe", date_of_birth="1990-01-01", personal_code="123456789")
    encrypted_first_name = cipher_suite.encrypt(encrypted_identity.first_name.encode())
    decrypted_first_name = cipher_suite.decrypt(encrypted_first_name).decode()
    encrypted_last_name = cipher_suite.encrypt(encrypted_identity.last_name.encode())
    decrypted_last_name = cipher_suite.decrypt(encrypted_last_name).decode()
    encrypted_date_of_birth = cipher_suite.encrypt(encrypted_identity.date_of_birth.encode())
    decrypted_date_of_birth = cipher_suite.decrypt(encrypted_date_of_birth).decode()
    encrypted_personal_code = cipher_suite.encrypt(encrypted_identity.personal_code.encode())
    decrypted_personal_code = cipher_suite.decrypt(encrypted_personal_code).decode()

    print("Encrypted First Name:", encrypted_first_name)
    print("Decrypted First Name:", decrypted_first_name)
    print("Encrypted Last Name:", encrypted_last_name)
    print("Decrypted Last Name:", decrypted_last_name)
    print("Encrypted Date of Birth:", encrypted_date_of_birth)
    print("Decrypted Date of Birth:", decrypted_date_of_birth)
    print("Encrypted Personal Code:", encrypted_personal_code)
    print("Decrypted Personal Code:", decrypted_personal_code)    


if __name__ == "__main__":
    try:
        master = input("Enter master password: ")
        vault = CryptoVault("my_passwords.dat", master)

        while True:
            choice = input(
                "\n1. Add Password \n2. Get Password \n3. Save Vault \n4. Exit\nChoice: "
            )

            if choice == "1":
                username = input("Username: ")
                password = input("Password: ")
                vault.add_password(username, password)
                print("Password added.")
            elif choice == "2":
                username = input("Username: ")
                password = vault.get_password(username)
                if password is not None:
                    print("Password:", password)
                else:
                    print("Not found")
            elif choice == "3":
                vault.save()
                print("Vault saved.")
            elif choice == "4":
                break
            else:
                print("Invalid choice")
    except Exception as error:
        print("Error:", error)


