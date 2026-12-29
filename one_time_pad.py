"""LPU - One-time pad (OTP) for "Безпека розподілених інформаційних систем", Lab 2.

Interactive (opens file windows):
    python one_time_pad.py

Command line:
    python one_time_pad.py encrypt message.txt                       new random key
    python one_time_pad.py encrypt message.txt --key-file pad.key    your own key file
    python one_time_pad.py encrypt message.txt --seed demo           repeatable key, NOT secure
    python one_time_pad.py decrypt message.txt.otp --key-file message.txt.key
"""
import argparse
import os
import random
import secrets
import sys


def otp_operation(data, key):
    """XOR each data byte with one key byte. The same step encrypts and decrypts."""
    if len(key) < len(data):
        raise ValueError(f"The key is too short: {len(key)} bytes for {len(data)} bytes of data.")
    return bytes(d ^ k for d, k in zip(data, key))


def random_key(length):
    """Key from the operating system's secure random generator."""
    return secrets.token_bytes(length)


def seed_key(length, seed):
    """Key that anyone who knows or guesses the seed can repeat. For demonstration only."""
    generator = random.Random(seed)
    return bytes(generator.randint(0, 255) for _ in range(length))


def read_file(path):
    with open(path, "rb") as f:
        return f.read()


def write_new_file(path, data):
    """Save data, but never replace an existing file: a lost key means a lost message."""
    with open(path, "xb") as f:
        f.write(data)
    print(f"Saved: {path}")


def encrypt_file(path, key_file=None, seed=None):
    """Save <path>.otp and, unless a key file was given, the new key as <path>.key."""
    data = read_file(path)
    if not data:
        raise ValueError("The file is empty.")
    targets = [path + ".otp"] + ([] if key_file else [path + ".key"])
    for target in targets:                          # check first, so nothing is half-saved
        if os.path.exists(target):
            raise FileExistsError(f"{target} already exists. Move or rename it first.")

    if key_file:
        key = read_file(key_file)
    elif seed is not None:
        key = seed_key(len(data), seed)
        print("Warning: a key made from a seed can be guessed. Use it only for demonstration.")
    else:
        key = random_key(len(data))

    encrypted = otp_operation(data, key)
    if not key_file:
        write_new_file(path + ".key", key)
    write_new_file(path + ".otp", encrypted)


def decrypt_file(path, key_file, output=None):
    """Save the original data, by default as <name>_decrypted<extension>."""
    if output is None:
        original = path[:-4] if path.lower().endswith(".otp") else path
        name, extension = os.path.splitext(original)
        output = f"{name}_decrypted{extension}"
    write_new_file(output, otp_operation(read_file(path), read_file(key_file)))


def choose_file(title):
    """Open a window to select a file."""
    import tkinter as tk                            # only needed for this window
    from tkinter import filedialog

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    path = filedialog.askopenfilename(title=title)
    root.destroy()
    if not path:
        raise ValueError("No file selected.")
    return path


def interactive():
    print("1. Encrypt a file\n2. Decrypt a file")
    action = input("Choose (1 or 2): ").strip()
    if action == "2":
        path = choose_file("Select the encrypted file")
        decrypt_file(path, choose_file("Select the key file"))
        return
    if action != "1":
        raise ValueError("Please choose 1 or 2.")

    path = choose_file("Select the file to encrypt")
    print("\n1. New random key (recommended)\n2. Existing key file\n3. Key from a seed (demonstration only)")
    choice = input("Choose (1, 2 or 3): ").strip()
    if choice == "1":
        encrypt_file(path)
    elif choice == "2":
        encrypt_file(path, key_file=choose_file("Select the key file"))
    elif choice == "3":
        encrypt_file(path, seed=input("Seed (number or text): "))
    else:
        raise ValueError("Please choose 1, 2 or 3.")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    parser = argparse.ArgumentParser(description="One-time pad for files")
    commands = parser.add_subparsers(dest="action", required=True)

    enc = commands.add_parser("encrypt", help="encrypt a file")
    enc.add_argument("file")
    source = enc.add_mutually_exclusive_group()
    source.add_argument("--key-file", help="use this key instead of a new random one")
    source.add_argument("--seed", help="make a repeatable key, for demonstration only")

    dec = commands.add_parser("decrypt", help="decrypt a file")
    dec.add_argument("file")
    dec.add_argument("--key-file", required=True)
    dec.add_argument("-o", "--output")

    try:
        if not argv:
            interactive()
            return 0
        args = parser.parse_args(argv)
        if args.action == "encrypt":
            encrypt_file(args.file, args.key_file, args.seed)
        else:
            decrypt_file(args.file, args.key_file, args.output)
        return 0
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
