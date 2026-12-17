from dataclasses import dataclass
from typing import Any, Protocol
from core.exceptions import (
    DataAnonymizerError,
    FormatError,
    SessionError,
    ValidationError,
)

@dataclass
class PipelineResult:
    data: Any
    session_id: str
    data_format: str
    operation: str
    success: bool = True

class FormatDetectorProtocol(Protocol):
    def detect(self, source: Any, format_hint: str | None = None) -> str:
        ...


class HandlerRegistryProtocol(Protocol):
    def get(self, data_format: str) -> Any:
        ...

class DetectorProtocol(Protocol):
    def detect(self, data: Any) -> Any:
        ...

class PolicyProtocol(Protocol):
    def build_plan(self, data: Any, findings: Any) -> Any:
        ...

class ProtectionEngineProtocol(Protocol):
    def apply(self, data: Any, plan: Any, session: Any) -> Any:
        ...

class SessionManagerProtocol(Protocol):
    def create_session(self, data_format: str) -> Any:
        ...

    def get_session(self, session_id: str) -> Any:
        ...

class MetadataHandlerProtocol(Protocol):
    def embed(
        self,
        data: Any,
        data_format: str,
        session_id: str
    ) -> Any:
        ...

    def extract(self, data: Any, data_format: str) -> tuple[Any, str]:
        ...

class RestorationEngineProtocol(Protocol):
    def restore(self, data: Any, session: Any) -> Any:
        ...

class TokenValidatorProtocol(Protocol):
    def validate(self, data: Any, session: Any) -> bool:
        ...

class DataValidatorProtocol(Protocol):
    def validate(self, data: Any, data_format: str) -> bool:
        ...

class DataGuardPipeline:
    def __init__(
        self,
        format_detector: FormatDetectorProtocol,
        handler_registry: HandlerRegistryProtocol,
        detector: DetectorProtocol,
        policy: PolicyProtocol,
        protection_engine: ProtectionEngineProtocol,
        session_manager: SessionManagerProtocol,
        metadata_handler: MetadataHandlerProtocol,
        restoration_engine: RestorationEngineProtocol,
        token_validator: TokenValidatorProtocol,
        data_validator: DataValidatorProtocol,
    ):

        self.format_detector = format_detector
        self.handler_registry = handler_registry
        self.detector = detector
        self.policy = policy
        self.protection_engine = protection_engine
        self.session_manager = session_manager
        self.metadata_handler = metadata_handler
        self.restoration_engine = restoration_engine
        self.token_validator = token_validator
        self.data_validator = data_validator

    def pseudonymize(
        self,
        source: Any,
        format_hint: str | None = None,
    ) -> PipelineResult:

        try:
            data_format = self.format_detector.detect(
                source,
                format_hint
            )

            handler = self.handler_registry.get(data_format)
            data = handler.load(source)
            self.data_validator.validate(
                data,
                data_format
            )

            findings = self.detector.detect(data)
            plan = self.policy.build_plan(
                data,
                findings
            )

            session = self.session_manager.create_session(
                data_format
            )

            protected_data = self.protection_engine.apply(
                data,
                plan,
                session
            )

            protected_data = self.metadata_handler.embed(
                protected_data,
                data_format,
                session.session_id
            )

            self.data_validator.validate(
                protected_data,
                data_format
            )

            return PipelineResult(
                data=protected_data,
                session_id=session.session_id,
                data_format=data_format,
                operation="pseudonymization"
            )
        except DataAnonymizerError:
            raise

        except Exception as exc:
            raise DataAnonymizerError(
                f"Pseudonymization failed: {exc}"
            ) from exc

    def deanonymize(
        self,
        source: Any,
        format_hint: str | None = None,
    ) -> PipelineResult:

        try:
            data_format = self.format_detector.detect(
                source,
                format_hint
            )

            handler = self.handler_registry.get(data_format)
            data = handler.load(source)
            self.data_validator.validate(
                data,
                data_format
            )

            data, session_id = self.metadata_handler.extract(
                data,
                data_format
            )

            if not session_id:
                raise SessionError(
                    "No session identifier found."
                )

            session = self.session_manager.get_session(
                session_id
            )

            if session is None:
                raise SessionError(
                    f"Session not found: {session_id}"
                )

            is_valid = self.token_validator.validate(
                data,
                session
            )

            if not is_valid:
                raise ValidationError(
                    "Token validation failed."
                )

            restored_data = self.restoration_engine.restore(
                data,
                session
            )

            self.data_validator.validate(
                restored_data,
                data_format
            )

            return PipelineResult(
                data=restored_data,
                session_id=session_id,
                data_format=data_format,
                operation="deanonymization"
            )

        except DataAnonymizerError:
            raise

        except Exception as exc:
            raise DataAnonymizerError(
                f"Deanonymization failed: {exc}"
            ) from exc