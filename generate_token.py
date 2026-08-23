from auth import create_token


if __name__ == "__main__":
    token = create_token()
    print(token)