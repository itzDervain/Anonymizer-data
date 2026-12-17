import json
import re
from pathlib import Path
from core.config import settings
from core.exceptions import (
    EncryptionError,
    SessionError,
    TokenError,
)
from security.encryption import Encryption

class TokenVault:
    FILE_EXTENSION = ".vault"
    FORMAT_VERSION = 1

    def __init__(self, storage_dir: Path | None = None):
        self.storage_dir = (
            Path(storage_dir)
            if storage_dir is not None
            else settings.sessions_dir
        )

        self.storage_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    @staticmethod
    def _validate_session_id(session_id: str) -> None:
        if not isinstance(session_id, str):
            raise SessionError("Invalid session identifier.")

        if not re.fullmatch(
            r"[A-Za-z0-9_-]{16,128}",
            session_id
        ):
            raise SessionError("Invalid session identifier.")

    def _get_path(self, session_id: str) -> Path:
        self._validate_session_id(session_id)

        return self.storage_dir / (
            session_id + self.FILE_EXTENSION
        )

    @staticmethod
    def _serialize(token_map: dict) -> bytes:
        if not isinstance(token_map, dict):
            raise TokenError("Invalid token mapping.")

        records = []
        for key, token in token_map.items():
            if (
                not isinstance(key, tuple)
                or len(key) != 2
                or not all(isinstance(item, str) for item in key)
                or not isinstance(token, str)
            ):
                raise TokenError(
                    "Invalid token mapping entry."
                )

            entity_type, original_value = key

            records.append({
                "entity_type": entity_type,
                "original_value": original_value,
                "token": token,
            })

        payload = {
            "version": TokenVault.FORMAT_VERSION,
            "mappings": records,
        }

        return json.dumps(
            payload,
            ensure_ascii=False,
            separators=(",", ":"),
        ).encode("utf-8")

    @staticmethod
    def _deserialize(data: bytes) -> dict:
        try:
            payload = json.loads(data.decode("utf-8"))

            if payload.get("version") != TokenVault.FORMAT_VERSION:
                raise TokenError(
                    "Unsupported vault version."
                )

            records = payload.get("mappings")

            if not isinstance(records, list):
                raise TokenError(
                    "Invalid vault structure."
                )

            token_map = {}

            for record in records:
                entity_type = record["entity_type"]
                original_value = record["original_value"]
                token = record["token"]

                if not all(
                    isinstance(item, str)
                    for item in (
                        entity_type,
                        original_value,
                        token,
                    )
                ):
                    raise TokenError(
                        "Invalid vault mapping."
                    )

                key = (entity_type, original_value)

                if key in token_map or token in token_map.values():
                    raise TokenError(
                        "Duplicate mapping detected."
                    )

                token_map[key] = token

            return token_map

        except TokenError:
            raise

        except Exception as exc:
            raise TokenError(
                "Unable to read token vault."
            ) from exc

    def save(
        self,
        session_id: str,
        token_map: dict,
    ) -> Path:

        path = self._get_path(session_id)
        if path.exists():
            raise SessionError(
                "A token vault already exists for this session."
            )

        try:
            serialized = self._serialize(token_map)

            encrypted = Encryption.encrypt(
                serialized,
                session_id.encode("utf-8"),
            )

            temporary_path = path.with_suffix(".tmp")

            try:
                with open(temporary_path, "xb") as file:
                    file.write(b"AIDGV1")
                    file.write(encrypted)
                    file.flush()

                temporary_path.replace(path)

            finally:
                if temporary_path.exists():
                    temporary_path.unlink()

            return path

        except (TokenError, SessionError, EncryptionError):
            raise

        except Exception as exc:
            raise SessionError(
                "Unable to save token vault."
            ) from exc

    def load(self, session_id: str) -> dict:
        path = self._get_path(session_id)

        if not path.is_file():
            raise SessionError(
                "Token vault not found for this session."
            )

        try:
            with open(path, "rb") as file:
                content = file.read()

            if not content.startswith(b"AIDGV1"):
                raise EncryptionError(
                    "Invalid token vault format."
                )

            encrypted = content[6:]
            decrypted = Encryption.decrypt(
                encrypted,
                session_id.encode("utf-8"),
            )

            return self._deserialize(decrypted)

        except (TokenError, SessionError, EncryptionError):
            raise

        except Exception as exc:
            raise SessionError(
                "Unable to load token vault."
            ) from exc

    def delete(self, session_id: str) -> None:
        path = self._get_path(session_id)

        if path.exists():
            path.unlink()

    def exists(self, session_id: str) -> bool:
        return self._get_path(session_id).is_file()