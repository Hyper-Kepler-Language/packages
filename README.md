# packages

The packages of [hkl](https://github.com/Hyper-Kepler-Language/hkl), in one place. Each
directory here is a package's own repository, as a git submodule pinned to a release
of it. `index.toml` lists them, with the version each is pinned to.

| Package | What it is | Systems | Needs |
|---|---|---|---|
| [`sqlite3`](https://github.com/Hyper-Kepler-Language/common-sqlite3) | SQLite 3.55 | windows-x64, linux-x64, linux-arm64 | nothing: built from source |
| [`zlib`](https://github.com/Hyper-Kepler-Language/common-zlib) | zlib 1.4 compression at a chosen level, CRC-32 and Adler-32 | windows-x64, linux-x64, linux-arm64 | nothing: built from source |
| [`crypto`](https://github.com/Hyper-Kepler-Language/common-crypto) | hashes, HMAC, HKDF, Argon2id, XChaCha20-Poly1305, X25519, Ed25519, random bytes (Monocypher) | windows-x64, linux-x64, linux-arm64 | nothing: built from source |
| [`sdl3`](https://github.com/Hyper-Kepler-Language/common-sdl3) | SDL 3: windows, rendering, input | windows-x64, linux-x64, linux-arm64 | the SDL3 library |
| [`raylib`](https://github.com/Hyper-Kepler-Language/common-raylib) | raylib: games and graphics | windows-x64, linux-x64, linux-arm64 | the raylib library |
| [`windows`](https://github.com/Hyper-Kepler-Language/common-windows) | the Windows API | windows-x64 | Windows |

## Using a package

Take one package straight from its repository, with git, in your program's `hkl.toml`:

```toml
[dependencies]
sqlite3 = { git = "https://github.com/Hyper-Kepler-Language/common-sqlite3", version = "0.1" }
```

hklc fetches it and writes the commit to `hkl.lock`.

Or take all of them at the versions pinned here, as a submodule of your project:

```
git submodule add https://github.com/Hyper-Kepler-Language/packages packages
git submodule update --init --recursive
```

```toml
[dependencies]
sqlite3 = "packages/sqlite3"
zlib = "packages/zlib"
```

A newer pin here comes with `git submodule update --remote packages` followed by
`git submodule update --init --recursive`.

## Adding or updating a package

A package is a repository of its own with `hkl.toml` (`name` and `version`), `lib.hkl`
and its other modules. Its releases are tags `vMAJOR.MINOR.PATCH` that match the
`version` of its `hkl.toml`. Bindings of C libraries have a raw layer per system,
`raw.<system>-<processor>.hkl`, made by `hklc bind` on or for that system.

1. Tag the release in the package's repository.
2. Here: `git submodule add <repository> <name>` (or, for a new version,
   `git -C <name> fetch --tags && git -C <name> checkout v<version>`).
3. Add or change its entry in `index.toml`.

CI checks that every entry of `index.toml` is a submodule, that each submodule is at
the commit of the tag its entry names, and that the tag matches the `version` in the
package's `hkl.toml`; and it builds the examples of every package on each system the
package is for.

## License

MIT, see `LICENSE`. Each package has its own license, in its repository.
