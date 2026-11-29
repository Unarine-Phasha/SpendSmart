from pathlib import Path
import secrets

root = Path(__file__).resolve().parents[1]
env_path = root / "backend" / ".env"
example_path = root / "backend" / ".env.example"
placeholder = "replace-with-a-long-random-secret-before-use"
if not env_path.exists():
    text = example_path.read_text(encoding="utf-8")
    text = text.replace(placeholder, secrets.token_urlsafe(48))
    env_path.write_text(text, encoding="utf-8")
    print("Created backend/.env with a fresh local secret key.")
else:
    text = env_path.read_text(encoding="utf-8")
    if placeholder in text:
        env_path.write_text(text.replace(placeholder, secrets.token_urlsafe(48)), encoding="utf-8")
        print("Generated a fresh secret key in backend/.env.")
    else:
        print("backend/.env already has a secret key; left it unchanged.")
