"""Checks index.toml against the submodules of the repository.

Every entry is a submodule of the same name; the submodule is at the commit of the tag
v<version> of its repository; that tag's hkl.toml has that name and version; and every
submodule has an entry.

With --matrix SYSTEM it prints, one per line, `name example` for each example of the
packages that are for SYSTEM and need no C library installed, and `name -` for the
others that are for SYSTEM (checked only).
"""

import subprocess
import sys
import tomllib


def git(*args, cwd="."):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


def submodules():
    found = {}
    try:
        text = git("config", "--file", ".gitmodules", "--get-regexp", r"^submodule\..*\.path$")
    except subprocess.CalledProcessError:
        return found
    for line in text.splitlines():
        key, path = line.split(" ", 1)
        name = key[len("submodule."):-len(".path")]
        found[path] = name
    return found


def main():
    with open("index.toml", "rb") as f:
        index = tomllib.load(f)

    if len(sys.argv) == 3 and sys.argv[1] == "--matrix":
        system = sys.argv[2]
        for name, entry in index.items():
            if system not in entry["systems"]:
                continue
            if entry["needs"] or not entry["examples"]:
                print(f"{name} -")
            else:
                for example in entry["examples"]:
                    print(f"{name} {example}")
        return 0

    errors = []
    paths = submodules()
    for name, entry in index.items():
        if name not in paths:
            errors.append(f"`{name}` is in index.toml but is no submodule")
            continue
        url = git("config", "--file", ".gitmodules", f"submodule.{paths[name]}.url").strip()
        if url.removesuffix(".git") != entry["repository"].removesuffix(".git"):
            errors.append(f"`{name}`: the submodule is {url}, index.toml says {entry['repository']}")
        tag = "v" + entry["version"]
        pinned = git("rev-parse", "HEAD", cwd=name).strip()
        git("fetch", "--quiet", "--tags", "origin", cwd=name)
        try:
            tagged = git("rev-parse", f"refs/tags/{tag}^{{commit}}", cwd=name).strip()
        except subprocess.CalledProcessError:
            errors.append(f"`{name}`: its repository has no tag {tag}")
            continue
        if pinned != tagged:
            errors.append(f"`{name}`: the submodule is at {pinned[:12]}, the tag {tag} at {tagged[:12]}")
        with open(f"{name}/hkl.toml", "rb") as f:
            manifest = tomllib.load(f)
        package = manifest.get("package", manifest)
        if package.get("name") != name:
            errors.append(f"`{name}`: its hkl.toml names the package `{package.get('name')}`")
        if package.get("version") != entry["version"]:
            errors.append(f"`{name}`: its hkl.toml has version {package.get('version')}, index.toml {entry['version']}")
    for path in paths:
        if path not in index:
            errors.append(f"the submodule `{path}` has no entry in index.toml")

    for error in errors:
        print(f"::error::{error}")
    if not errors:
        print(f"index.toml: {len(index)} packages, each pinned to its tag")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
