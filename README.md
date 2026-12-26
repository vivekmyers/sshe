# sshe

Bring your environment and aliases to SSH sessions with a local `~/.sshrc`. `sshe` reads this Tcl file on your machine and sends only the settings you select over SSH. No manual `scp`, remote `sshe` install, or `sshd` changes needed. The `.sshrc` file itself stays local.

`sshe` is a small Tcl/Expect wrapper around OpenSSH. It can also answer login prompts like `sshpass`.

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

### Local `~/.sshrc`

If you don't have a `~/.sshrc`, try [the example](examples/sshrc.example). Its `export {SSHE_GREETING=hello from sshe}` passes a value to a remote command without transferring any config files:

```sh
cp -n examples/sshrc.example ~/.sshrc
sshe devbox 'echo "$SSHE_GREETING"'  # prints: hello from sshe
```

To forward your local editor setting and add an `ll` alias in interactive Zsh sessions, uncomment these lines in `~/.sshrc`:

```tcl
export EDITOR
send code {alias ll='ls -l'} zsh
```

If `EDITOR` is unset, `sshe` warns and skips it. Interactive logins write startup hooks under `~/.cache/sshe` on the host. `send code` snippets and `send rc` file copies also persist there, even when you run a single command.

`auth key` sends the private key itself, not an agent socket. Use it only with hosts you trust. See [security notes](SECURITY.md).

Use plain `ssh` for file transfers. If a login gets stuck, try `sshe +v devbox`.

Run `make test` for the offline tests.
