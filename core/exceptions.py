class DataAnonymizerError(Exception):
    pass

class ConfigurationError(DataAnonymizerError):
    pass

class FormatError(DataAnonymizerError):
    pass

class DetectionError(DataAnonymizerError):
    pass

class ProtectionError(DataAnonymizerError):
    pass

class TokenError(DataAnonymizerError):
    pass

class EncryptionError(DataAnonymizerError):
    pass

class SessionError(DataAnonymizerError):
    pass

class RestorationError(DataAnonymizerError):
    pass

class ValidationError(DataAnonymizerError):
    pass

class MetadataError(DataAnonymizerError):
    pass

class IntegrityError(DataAnonymizerError):
    pass