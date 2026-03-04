"""
instagram_login.py — Run this ONCE to save your Instagram session locally.
After this, the main app will use the saved session automatically.

Usage:
    python instagram_login.py
"""

import os
import instaloader
import getpass

def main():
    print("\n" + "="*50)
    print("  Instagram One-Time Login")
    print("="*50)
    print("\nThis saves a session file locally so the app can")
    print("fetch Instagram captions without logging in every time.")
    print("\nYour password is NOT stored — only a session token.\n")

    username = input("Instagram username: ").strip()
    password = getpass.getpass("Instagram password: ")

    L = instaloader.Instaloader()

    try:
        L.login(username, password)
        session_file = os.path.join(os.path.dirname(__file__), ".instagram_session")
        L.save_session_to_file(session_file)

        env_path = os.path.join(os.path.dirname(__file__), ".env")
        lines = []
        if os.path.exists(env_path):
            with open(env_path, "r") as f:
                lines = f.readlines()

        found = False
        for i, line in enumerate(lines):
            if line.startswith("INSTAGRAM_USERNAME="):
                lines[i] = f"INSTAGRAM_USERNAME={username}\n"
                found = True
                break
        if not found:
            lines.append(f"INSTAGRAM_USERNAME={username}\n")

        with open(env_path, "w") as f:
            f.writelines(lines)

        print(f"\n[OK] Login successful! Session saved.")
        print(f"     File: .instagram_session")
        print(f"     Username saved to .env\n")
        print("You won't need to do this again unless Instagram logs you out.\n")

    except Exception as e:
        print(f"\n[ERROR] Login failed: {e}")
        print("Make sure your username/password are correct.")
        print("If you have 2FA enabled, you may need to temporarily disable it.\n")

if __name__ == "__main__":
    main()
