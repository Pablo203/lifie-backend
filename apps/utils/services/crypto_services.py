
from lifie_backend.settings import ENCRYPTION_KEY
from cryptography.fernet import Fernet

class CryptoService:
    def __init__(self) -> None:
        self.cipher = Fernet(ENCRYPTION_KEY)

    def encrypt_data(self, data: str) -> str:
        return self.cipher.encrypt(data.encode()).decode()

    def decrypt_data(self, encrypted_data: str) -> str:
        return self.cipher.decrypt(encrypted_data.encode()).decode()