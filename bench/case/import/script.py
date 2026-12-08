
import json
from datetime import datatime  # BUG 1: Incorrect import name


def create_user(name, email, role="user"):
    user = {
        "name": name,
        "email": email,
        "role": role
    }

    return json.dumps(user)


def get_username(user_data):
    data = json.loads(user_data)
    return data["username"]  # BUG 2: Wrong dictionary key


if __name__ == "__main__":
    user = create_user("Kanak", "kanak@example.com")
    print(get_username(user))
