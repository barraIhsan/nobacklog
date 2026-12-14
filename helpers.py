import rich
from rich.theme import Theme
from rich.console import Console
custom_theme = Theme({
    "err": "bold red",
    "warn": "bold yellow",
    "success": "bold green"
})

consoleTheme = Console(theme=custom_theme)

def choose_from_list(title, options):
    # Show a numbered list and return the chosen text.
    print(title)
    number = 1
    for option in options:
        print(f"{number}. {option}")
        number = number + 1

    while True:
        choice = input(f"Pilih (1-{len(options)}): ").strip()
        if choice.isdigit():
            index = int(choice) - 1
            if index >= 0 and index < len(options):
                return options[index]
        print("Pilihan tidak valid.")


def choose_option_with_keep(title, options, current):
    # Same as choose_from_list, but empty input keeps the old value.
    print(f"{title} (sekarang: {current})")
    number = 1
    for option in options:
        print(f"{number}. {option}")
        number = number + 1

    while True:
        choice = input("Pilih nomor (kosongkan untuk tetap): ").strip()
        if choice == "":
            return current
        if choice.isdigit():
            index = int(choice) - 1
            if index >= 0 and index < len(options):
                return options[index]
        print("Pilihan tidak valid.")


def ask_number(text):
    # Return a number, or None if the user leaves it empty.
    while True:
        value = input(text).strip()
        if value == "":
            return None
        if value.isdigit():
            return int(value)
        print("Masukkan angka yang benar.")


def ask_score_with_keep(text, current):
    if current is None:
        current_text = ""
    else:
        current_text = str(current)

    while True:
        value = input(f"{text} [{current_text}]: ").strip()
        if value == "":
            return current
        try:
            return float(value)
        except ValueError:
            print("Masukkan angka yang benar.")


def input_with_keep(text, current):
    if current is None:
        current = ""

    value = input(f"{text} [{current}]: ").strip()
    if value == "":
        return current
    return value
