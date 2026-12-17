import hashlib
import hmac
from security.key_manager import KeyManager
from core.exceptions import EncryptionError

class Integrity:
    CONTEXT = b"AI_DATA_GUARD_INTEGRITY_V1"

    @classmethod
    def _get_integrity_key(cls) -> bytes:
        master_key = KeyManager.get_key()

        return hmac.new(
            master_key,
            cls.CONTEXT,
            hashlib.sha256,
        ).digest()

    @classmethod
    def generate_signature(cls, data: bytes) -> str:
        if not isinstance(data, bytes):
            raise EncryptionError(
                "Integrity input must be bytes."
            )

        key = cls._get_integrity_key()

        return hmac.new(
            key,
            data,
            hashlib.sha256,
        ).hexdigest()

    @classmethod
    def verify_signature(
        cls,
        data: bytes,
        signature: str,
    ) -> bool:

        if not isinstance(data, bytes):
            raise EncryptionError(
                "Integrity input must be bytes."
            )

        if not isinstance(signature, str):
            return False

        expected_signature = cls.generate_signature(data)

        return hmac.compare_digest(
            expected_signature,
            signature,
        )

    @classmethod
    def verify_or_raise(
        cls,
        data: bytes,
        signature: str,
    ) -> None:

        if not cls.verify_signature(data, signature):
            raise EncryptionError(
                "Integrity verification failed. Data may have been modified."
            )