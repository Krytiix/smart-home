class ProviderError(Exception):
    code = "PROVIDER_ERROR"

class ProviderConnectionError(ProviderError):
    code = "PROVIDER_CONNECTION_FAILED"

class ProviderTimeoutError(ProviderError):
    code = "PROVIDER_TIMEOUT"

class ProviderAuthenticationError(ProviderError):
    code = "PROVIDER_AUTHENTICATION_FAILED"

class ProviderResponseError(ProviderError):
    code = "PROVIDER_INVALID_RESPONSE"

class ProviderConfigurationError(ProviderError):
    code = "PROVIDER_CONFIGURATION_ERROR"

class HouseholdUnavailableError(ProviderError):
    code = "HOUSEHOLD_UNAVAILABLE"