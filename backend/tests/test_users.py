import httpx
from getpass import getpass

BASE_URL = "http://127.0.0.1:8000/api/v1"


def login_user():

    print("\nOmniAgent AI - Login Test")

    email = input("Email: ").strip()
    password = getpass("Password: ")

    try:
        response = httpx.post(
            f"{BASE_URL}/auth/login",
            json={
                "email": email,
                "password": password
            },
            timeout=30
        )

        if response.status_code == 200:

            print("\nLogin successful!")
            print("Email:", email)
            print("Status code:", response.status_code)

            return response.json()

        else:

            print("\nLogin failed!")
            print("Status code:", response.status_code)
            print("Response:", response.text)

    except httpx.RequestError as e:

        print("Connection error:", e)

    return None


if __name__ == "__main__":

    user = login_user()

    if user is not None:

        print("Single-user test completed successfully.")