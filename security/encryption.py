import secrets
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from core.exceptions import EncryptionError
from security.key_manager import KeyManager

class Encryption:
    NONCE_SIZE = 12

    @staticmethod
    def encrypt(
        data: bytes,
        associated_data: bytes,
    ) -> bytes:

        if not isinstance(data, bytes):
            raise EncryptionError(
                "Encryption input must be bytes."
            )

        try:
            key = KeyManager.get_key()
            nonce = secrets.token_bytes(
                Encryption.NONCE_SIZE
            )

            cipher = AESGCM(key)

            encrypted = cipher.encrypt(
                nonce,
                data,
                associated_data,
            )

            return nonce + encrypted

        except EncryptionError:
            raise

        except Exception as exc:
            raise EncryptionError(
                "Encryption failed."
            ) from exc

    @staticmethod
    def decrypt(
        encrypted_data: bytes,
        associated_data: bytes,
    ) -> bytes:

        if not isinstance(encrypted_data, bytes):
            raise EncryptionError(
                "Encrypted input must be bytes."
            )

        if len(encrypted_data) <= Encryption.NONCE_SIZE:
            raise EncryptionError(
                "Invalid encrypted data."
            )

        try:
            key = KeyManager.get_key()

            nonce = encrypted_data[:Encryption.NONCE_SIZE]
            ciphertext = encrypted_data[Encryption.NONCE_SIZE:]

            cipher = AESGCM(key)

            return cipher.decrypt(
                nonce,
                ciphertext,
                associated_data,
            )

        except EncryptionError:
            raise

        except Exception as exc:
            raise EncryptionError(
                "Decryption failed. Data may be corrupted or the key may be incorrect."
            ) from exc