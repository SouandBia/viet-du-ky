import json
from pathlib import Path
from urllib.parse import urlsplit

try:
    import tomllib
except ModuleNotFoundError:
    import tomli as tomllib

ROOT = Path(__file__).resolve().parents[1]


def check():
    frontend = json.loads(
        (ROOT / "frontend/package-lock.json").read_text(encoding="utf-8")
    )
    installer_hooks = set()
    for name, package in frontend["packages"].items():
        if not name:
            continue
        if package.get("inBundle") and name.startswith(
            "node_modules/@tailwindcss/oxide-wasm32-wasi/node_modules/"
        ):
            if package.get("hasInstallScript"):
                raise ValueError(f"Unexpected bundled lifecycle hook: {name}")
            continue
        url = urlsplit(package["resolved"])
        if (
            url.scheme != "https"
            or url.netloc != "registry.npmjs.org"
            or not package["integrity"].startswith("sha512-")
        ):
            raise ValueError(f"Unexpected npm package source or digest: {name}")
        if package.get("hasInstallScript"):
            installer_hooks.add(name)
    if installer_hooks - {"node_modules/esbuild", "node_modules/fsevents"}:
        raise ValueError("New npm install hooks require review.")
    with (ROOT / "backend/uv.lock").open("rb") as lock:
        backend = tomllib.load(lock)
    for package in backend["package"]:
        if package["name"] == "viet-du-ky" and package["source"] == {"virtual": "."}:
            continue
        if package["source"] != {"registry": "https://pypi.org/simple"}:
            raise ValueError(f"Unexpected Python package source: {package['name']}")
        for artifact in package.get("wheels", []) + (
            [package["sdist"]] if "sdist" in package else []
        ):
            url = urlsplit(artifact["url"])
            if (
                url.scheme != "https"
                or url.netloc != "files.pythonhosted.org"
                or not artifact["hash"].startswith("sha256:")
            ):
                raise ValueError(
                    f"Unexpected Python file source or digest: {package['name']}"
                )
    print("Lockfile registry origins, hashes and npm lifecycle flags checked.")


if __name__ == "__main__":
    check()
