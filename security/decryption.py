from security.encryption import Encryption
from core.exceptions import EncryptionError

class Decryption:

    @staticmethod
    def decrypt(
        encrypted_data: bytes,
        associated_data: bytes,
    ) -> bytes:

        try:
            return Encryption.decrypt(
                encrypted_data,
                associated_data,
            )

        except EncryptionError:
            raise

        except Exception as exc:
            raise EncryptionError(
                "Decryption operation failed."
            ) from exc