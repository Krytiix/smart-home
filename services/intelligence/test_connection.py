import httpx
from clients.home_assistant import home_assistant_client
from exceptions.provider import ProviderError

try:
    result = home_assistant_client.check_connection()

    print("Connection successful")
    print(result)
except httpx.HTTPStatusError as error:
    print(f"HTTP error: {error.response.status_code}")

except httpx.RequestError as error:
    print(f"Connection failed: {error}")

except ValueError as error:
    print(error)

except ProviderError as error:
    print(f"{error.code}: {error}")