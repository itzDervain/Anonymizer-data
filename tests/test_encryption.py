import pytest
from security.encryption import Encryption
from security.integrity import Integrity
from core.exceptions import EncryptionError


class TestEncryption:
    def test_encrypt_decrypt(self):
        original = b"Sensitive information"

        encrypted = Encryption.encrypt(
            original,
            associated_data=b"test",
        )

        decrypted = Encryption.decrypt(
            encrypted,
            associated_data=b"test",
        )

        assert decrypted == original
        assert encrypted != original

    def test_encryption_produces_different_results(self):
        original = b"Sensitive information"

        first = Encryption.encrypt(
            original,
            associated_data=b"test",
        )

        second = Encryption.encrypt(
            original,
            associated_data=b"test",
        )

        assert first != second

    def test_decryption_with_wrong_associated_data(self):
        encrypted = Encryption.encrypt(
            b"Sensitive information",
            associated_data=b"test",
        )

        with pytest.raises(Exception):
            Encryption.decrypt(
                encrypted,
                associated_data=b"wrong",
            )

    def test_integrity_signature(self):
        data = b"Important data"
        signature = Integrity.generate_signature(data)

        assert Integrity.verify_signature(
            data,
            signature,
        )

    def test_integrity_detects_modification(self):
        data = b"Original data"
        signature = Integrity.generate_signature(data)

        assert not Integrity.verify_signature(
            b"Modified data",
            signature,
        )

    def test_integrity_rejects_invalid_signature(self):
        with pytest.raises(EncryptionError):
            Integrity.verify_or_raise(
                b"Important data",
                "invalid_signature",
            )