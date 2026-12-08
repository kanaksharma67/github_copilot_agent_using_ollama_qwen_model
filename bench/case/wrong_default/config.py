
def load_config(config={}):  # BUG 1: Mutable default argument
    config["debug"] = True
    config["timeout"] = "30"  # BUG 2: Wrong type (string instead of int)

    return config


def get_timeout(config=None):
    if config is None:
        config = load_config()

    return config.get("time_out", 60)  # BUG 3: Wrong key


if __name__ == "__main__":
    print(get_timeout())
    print(load_config())
