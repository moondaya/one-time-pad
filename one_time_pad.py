# One time Pad (OTP) Encryption/Decryption Tool
# This script allows you to encrypt and decrypt files using the One Time Pad method.

import os
import random
import tkinter as tk
from tkinter import filedialog  #Python's built-in toolkit for creating windows.

def choose_file(title="Select a file"):
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)   # For user to see the window in front
    file_path = filedialog.askopenfilename(title=title)
    root.destroy()
    return file_path

def otp_operation(data, key):
    """XORs data with key. Works for both encryption and decryption."""
    return bytes([d ^ k for d, k in zip(data, key)])

# option to use generated key or chosen key  

def get_key(data_length):
    print("\n--- Key Selection ---")
    print("1. Generate a new key from a SEED (Deterministic)")
    print("2. Select an existing KEY FILE from disk")
    choice = input("Choose (1 or 2): ")

    if choice == '1':
        seed_val = input("Enter your secret seed (any number or text): ")
        random.seed(seed_val)
        # Generate a key exactly the same length as the data
        return bytes([random.randint(0, 255) for _ in range(data_length)])
    else:
        print("Please select your key file...")
        key_path = choose_file("Select Key File")
        with open(key_path, 'rb') as f:    # read the key file as binary rb means read binary
            return f.read()
# Selecting file to be encrypted  
def main():
    # 1. Select the file to process
    print("Select the file you want to encrypt/decrypt...")
    file_path = choose_file("Select Target File")
    if not file_path:
        print("No file selected.")
        return

    try:
        # 2. Read the target file
        with open(file_path, 'rb') as f:
            original_data = f.read()
        
        # 3. Get the key (either from seed or file)
        key = get_key(len(original_data))

        #CHECK POINT WARNING !!!! The chosen key must be equal/longer than the text  
        if len(key) < len(original_data):
            print("Error: Key is shorter than the data! OTP requires equal length.")
            return

        # 4. Perform Encryption
        encrypted_data = otp_operation(original_data, key)
        
        # 5. Save Encrypted File
        base, ext = os.path.splitext(file_path)
        enc_path = base + "_encrypted" + ext
        with open(enc_path, 'wb') as f:
            f.write(encrypted_data)
        print(f"\n[SUCCESS] Encrypted file saved: {enc_path}")

        # 6. Perform Decryption (Verification)
        decrypted_data = otp_operation(encrypted_data, key)
        
        # 7. Save Decrypted File
        dec_path = base + "_decrypted" + ext
        with open(dec_path, 'wb') as f:
            f.write(decrypted_data)
        print(f"[SUCCESS] Decrypted file saved: {dec_path}")

        #8. Print Key 
        Key_path = base + "_key" + ext
        with open(Key_path, 'wb') as f:
            f.write(key)
        print(f"[SUCCESS] Key file saved: {Key_path}")


    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()