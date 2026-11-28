from pathlib import Path
from secrets import token_urlsafe

ROOT = Path(__file__).resolve().parents[1]
KEYS = {
    "POSTGRES_PASSWORD",
    "POSTGRES_ADMIN_PASSWORD",
    "JWT_SECRET_KEY",
    "S3_ACCESS_KEY",
    "S3_SECRET_KEY",
    "PAYMENT_WEBHOOK_SECRET",
}


def main():
    template = (ROOT / ".env.example").read_text(encoding="utf-8").splitlines()
    env_path = ROOT / ".env"
    if env_path.exists():
        existing = env_path.read_text(encoding="utf-8")
        names = {
            line.split("=", 1)[0].strip()
            for line in existing.splitlines()
            if "=" in line
        }
        fresh = [line for line in template if line.split("=", 1)[0] not in names]
        mode = "a"
    else:
        fresh = template
        mode = "x"

    lines = [
        f"{line[:-1]}={token_urlsafe(36)}"
        if line.endswith("=") and line[:-1] in KEYS
        else line
        for line in fresh
        if line and "=" in line
    ]
    if lines:
        with env_path.open(mode, encoding="utf-8") as env:
            if mode == "a":
                env.write("\n")
            env.write("\n".join(lines) + "\n")
    print("Local .env is available.")


if __name__ == "__main__":
    main()
