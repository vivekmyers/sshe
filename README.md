# sshe

`sshe` is a small `sshpass`-style wrapper written in Tcl/Expect. It answers SSH login prompts for you and can send your environment, shell snippets, or a private key after login. No changes to `sshd` needed.

## Install

You need OpenSSH, `base64`, and Expect built with Tcl 8.6 or newer.

```sh
# macOS (use Homebrew's Expect instead of the system one)
brew install expect
export PATH="$(brew --prefix expect)/bin:$PATH"

# Debian / Ubuntu
sudo apt install expect openssh-client coreutils
```

 Install from [the source repository](https://github.com/vivekmyers/sshe):

```sh
 git clone https://github.com/vivekmyers/sshe.git
 cd sshe
make install
export PATH="$HOME/.local/bin:$PATH"
sshe --help
```

That installs to `~/.local/bin`. Use `make install PREFIX=/some/path` to pick another prefix, and `make uninstall` with the same prefix to remove it.

## Use

```sh
sshe devbox
sshe -p 2222 user@devbox
sshe devbox 'hostname'
```

Settings go in `~/.sshrc`, a local Tcl file. If you don't have one, start with [the example](examples/sshrc.example):

```sh
cp -n examples/sshrc.example ~/.sshrc
sshe devbox 'echo "$SSHE_GREETING"'
```

`export EDITOR` forwards your local `EDITOR`. If it's unset, `sshe` warns, skips that variable, and continues. Use `export {SSHE_GREETING=hello from sshe}` to send a literal value instead.

`send rc` copies a shell file and `send code` sends a snippet; both are for interactive shell startup.

`auth key` sends the private key itself, not an agent socket. Use it only with hosts you trust. See [security notes](SECURITY.md).

Use plain `ssh` for file transfers. If a login gets stuck, try `sshe +v devbox`.

Run `make test` for the offline tests.
