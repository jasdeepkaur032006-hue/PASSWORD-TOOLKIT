import random
import string
import re


def generate_password(length, use_lower, use_upper, use_digits, use_special):
    lower = string.ascii_lowercase
    upper = string.ascii_uppercase
    digits = string.digits
    symbols = "!@#$%^&*()-_=+[]{};:,.<>?/"

    pool = ""
    required_chars = []

    if use_lower:
        pool += lower
        required_chars.append(random.choice(lower))
    if use_upper:
        pool += upper
        required_chars.append(random.choice(upper))
    if use_digits:
        pool += digits
        required_chars.append(random.choice(digits))
    if use_special:
        pool += symbols
        required_chars.append(random.choice(symbols))

    if not pool:
        return None

    remaining_length = max(length - len(required_chars), 0)
    password = required_chars + [random.choice(pool) for _ in range(remaining_length)]
    random.shuffle(password)

    return ''.join(password)


def check_password_strength(password):
    mistakes = []
    suggestions = []
    score = 0

    length = len(password)

    if length < 8:
        mistakes.append("Password is too short (less than 8 characters).")
        suggestions.append("Use at least 8-12 characters, ideally 16+.")
    elif length < 12:
        score += 1
        suggestions.append("Consider using 12+ characters for better security.")
    else:
        score += 2

    if not re.search(r"[a-z]", password):
        mistakes.append("No lowercase letters found.")
        suggestions.append("Add lowercase letters (a-z).")
    else:
        score += 1

    if not re.search(r"[A-Z]", password):
        mistakes.append("No uppercase letters found.")
        suggestions.append("Add uppercase letters (A-Z).")
    else:
        score += 1

    if not re.search(r"[0-9]", password):
        mistakes.append("No digits found.")
        suggestions.append("Add numbers (0-9).")
    else:
        score += 1

    if not re.search(r"[!@#$%^&*()\-_=+\[\]{};:,.<>?/]", password):
        mistakes.append("No special characters found.")
        suggestions.append("Add special characters (!@#$%^&* etc.).")
    else:
        score += 1

    if re.search(r"(.)\1{2,}", password):
        mistakes.append("Contains repeated characters (e.g., 'aaa', '111').")
        suggestions.append("Avoid repeating the same character multiple times in a row.")
        score -= 1

    common_patterns = ["1234", "abcd", "password", "qwerty", "admin", "letmein"]
    lowered = password.lower()
    for pattern in common_patterns:
        if pattern in lowered:
            mistakes.append(f"Contains a common/predictable pattern: '{pattern}'.")
            suggestions.append("Avoid common words, keyboard patterns, and dictionary words.")
            score -= 1
            break

    if re.search(r"(012|123|234|345|456|567|678|789|890)", password):
        mistakes.append("Contains sequential numbers (e.g., '123').")
        suggestions.append("Avoid sequential number patterns.")
        score -= 1

    if re.search(r"(abc|bcd|cde|def|xyz)", lowered):
        mistakes.append("Contains sequential letters (e.g., 'abc').")
        suggestions.append("Avoid sequential letter patterns.")
        score -= 1

    if score <= 2:
        strength_label = "Weak"
    elif score <= 4:
        strength_label = "Medium"
    elif score <= 5:
        strength_label = "Strong"
    else:
        strength_label = "Very Strong"

    return strength_label, mistakes, suggestions, score


def ask_yes_no(prompt):
    answer = input(prompt).strip().lower()
    return answer == "y"


def ask_character_types():
    print("\nChoose which character types to include:")
    use_lower = ask_yes_no("Include lowercase letters (a-z)? (y/n): ")
    use_upper = ask_yes_no("Include uppercase letters (A-Z)? (y/n): ")
    use_digits = ask_yes_no("Include numbers (0-9)? (y/n): ")
    use_special = ask_yes_no("Include special characters (!@#$%^&* etc.)? (y/n): ")

    if not any([use_lower, use_upper, use_digits, use_special]):
        print("\nYou must select at least one character type.")
        return ask_character_types()

    return use_lower, use_upper, use_digits, use_special


def ask_length():
    while True:
        raw = input("\nEnter desired password length (minimum 4): ").strip()
        if raw.isdigit() and int(raw) >= 4:
            return int(raw)
        print("Please enter a valid number that is 4 or greater.")


def main():
    print("=" * 50)
    print("              PASSWORD TOOLKIT")
    print("=" * 50)

    choice = input("\nWould you like to (1) Create a password or (2) Check password strength? Enter 1 or 2: ").strip()

    if choice == "1":
        use_lower, use_upper, use_digits, use_special = ask_character_types()
        length = ask_length()

        password = generate_password(length, use_lower, use_upper, use_digits, use_special)

        print(f"\nGenerated password: {password}")

        again = input("\nWould you like to check the strength of this generated password too? (y/n): ").strip().lower()
        if again == "y":
            strength_label, mistakes, suggestions, score = check_password_strength(password)
            print(f"\nStrength: {strength_label} (Score: {score})")
            if mistakes:
                print("\nIssues found:")
                for m in mistakes:
                    print(f" - {m}")
            if suggestions:
                print("\nSuggestions:")
                for s in suggestions:
                    print(f" - {s}")

    elif choice == "2":
        password = input("Enter the password you want to check: ").strip()
        strength_label, mistakes, suggestions, score = check_password_strength(password)

        print(f"\nPassword Strength: {strength_label} (Score: {score})")

        if mistakes:
            print("\nMistakes found:")
            for m in mistakes:
                print(f" - {m}")
        else:
            print("\nNo major mistakes found!")

        if suggestions:
            print("\nSuggestions to improve:")
            for s in suggestions:
                print(f" - {s}")

    else:
        print("Invalid choice. Please enter 1 or 2.")


if __name__ == "__main__":
    main()