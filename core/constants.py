from enum import Enum

class DataFormat(str, Enum):
    DATAFRAME = "dataframe"
    CSV = "csv"
    EXCEL = "xlsx"
    EXCEL_LEGACY = "xls"
    JSON = "json"

class ProtectionMethod(str, Enum):
    TOKENIZATION = "tokenization"
    MASKING = "masking"
    GENERALIZATION = "generalization"
    SUPPRESSION = "suppression"
    PRESERVATION = "preservation"

class SensitivityLevel(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class SessionStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    EXPIRED = "expired"
    INVALID = "invalid"

class OperationType(str, Enum):
    PSEUDONYMIZATION = "pseudonymization"
    DEANONYMIZATION = "deanonymization"

class TokenType(str, Enum):
    PERSON = "PERSON"
    EMAIL = "EMAIL"
    PHONE = "PHONE"
    ADDRESS = "ADDRESS"
    COMPANY = "COMPANY"
    LOCATION = "LOCATION"
    FINANCIAL = "FINANCIAL"
    IDENTIFIER = "IDENTIFIER"
    CUSTOM = "CUSTOM"

DEFAULT_TOKEN_PREFIX = "PSEUDO"
DEFAULT_ENCODING = "utf-8"
SESSION_METADATA_FIELD = "__pseudo_metadata__"
SESSION_ID_FIELD = "session_id"
TOKEN_PATTERN = r"\[PSEUDO_[A-Z]+_[A-F0-9]+\]"
SUPPORTED_EXTENSIONS = {
    ".csv": DataFormat.CSV,
    ".xlsx": DataFormat.EXCEL,
    ".xls": DataFormat.EXCEL_LEGACY,
    ".json": DataFormat.JSON,
}