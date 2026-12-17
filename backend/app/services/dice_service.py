import secrets


def roll_dice() -> dict:
    result = secrets.randbelow(6) + 1

    return {
        "result": result,
        "message": f"На кубике выпало {result}.",
    }