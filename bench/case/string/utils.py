
def format_username(username):
    username = username.strip

    return username.capitalize()


def generate_email(name, domain="gmail.com"):
    name = name.lower().replace(" ", "_")
    return name + "@" + domain


def extract_domain(email):
    parts = email.split("@")
    return parts[1].upper()  # BUG: Domain should be lowercase


if __name__ == "__main__":
    print(format_username("  kanak sharma  "))
    print(generate_email("Kanak Sharma"))
    print(extract_domain("kanak@gmail.com"))
