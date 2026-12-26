# Security and trust model

`sshe` is for trusted destinations. Use plain OpenSSH for general-purpose SSH. Do not alias `ssh` to `sshe` globally. Verify server identity normally and honor restrictions set by the server operator.

- **Config runs locally.** `~/.sshrc` is executable Tcl with the privileges of your local account. Only load a file you own and trust. Keep it private (`chmod 600 ~/.sshrc`) and out of version control. Do not blindly copy config from other people.
- **Data goes to the destination.** Selected exports and snippets are sent over the authenticated SSH session to every destination reached with the wrapper. Base64 is encoding, not an additional layer of protection from the destination. Do not export tokens, passwords, other credentials, or sensitive files. Remote startup scripts, administrators, and session recorders can see what the session receives.
- **Remote files persist.** `sshe` writes under `$HOME/.cache/sshe` on the destination, using shared filenames and the remote umask. This cache is not a secret store or isolated by session. Use only an account and home directory you control. After all wrapped sessions have ended, inspect and remove only the `sshe` cache if you no longer need it.
- **`auth key` is private-key transfer, not agent forwarding.** This opt-in directive reads a private key on the client and sends the key itself to the destination for `ssh-add`. It is not needed for normal SSH login. The destination can retain a copy. The remote agent is not automatically torn down on logout. If you used it, identify and stop only the agent started by that session when it is no longer needed. If a destination may have retained or exposed your key, revoke it at the services that trust it and replace it. For normal login use OpenSSH's `IdentityFile`/`-i`, which does not copy the private key to the server; for onward connections consider `ProxyJump` where applicable.
- **`auth on` answers prompts by matching text.** It cannot reliably establish who produced the prompt. Leave it unset unless you explicitly trust the destination and the prompts you are automating. Treat diagnostic output and session transcripts as sensitive.

## Reporting a security issue

Use the repository's private vulnerability reporting feature if available, or contact the maintainer privately. Include the affected revision, OS, and a minimal example with a disposable account and synthetic values. Do not post live credentials, private config, or raw session logs.
