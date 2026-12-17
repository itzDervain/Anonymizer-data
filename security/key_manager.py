import base64
import os
import secrets
from core.exceptions import EncryptionError

class KeyManager:
    ENV_KEY_NAME = "AI_DATA_GUARD_MASTER_KEY"

    @classmethod
    def generate_key(cls) -> str:
        return base64.b64encode(
            secrets.token_bytes(32)
        ).decode("ascii")

    @classmethod
    def get_key(cls) -> bytes:
        encoded_key = os.environ.get(cls.ENV_KEY_NAME)

        if not encoded_key:
            raise EncryptionError(
                "Master encryption key is not configured."
            )

        try:
            key = base64.b64decode(
                encoded_key,
                validate=True
            )

            if len(key) != 32:
                raise EncryptionError(
                    "Master key must contain exactly 32 bytes."
                )

            return key

        except EncryptionError:
            raise

        except Exception as exc:
            raise EncryptionError(
                "Invalid master encryption key."
            ) from exc