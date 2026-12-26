# First release checklist

 A push to GitHub is not a release. Complete these checks before public distribution.

- [ ] Confirm the repository owner, public URL, and redistribution license. Add the approved `LICENSE` with the correct attribution before distributing.
- [ ] Review the opt-in prompt automation and private-key transfer paths for trusted-host use. Keep both out of the default example, and verify the documented behavior around remote cache permissions, session isolation, and agent lifetime.
- [ ] Confirm the Linux and macOS CI jobs pass on the release revision. The offline fixture exercises the wrapper and shell bootstrap, not OpenSSH transport or authentication.
- [ ] On a disposable server/account, verify both a remote command (including a nonzero exit status) and an interactive session using non-secret data. Check the advertised shell hooks, cache cleanup, and that plain `ssh` still works. Exercise a second concurrent session if advertising that use case.
 - [ ] Run `make test`, staged install, `sshe --help`, `sshe -V`, and uninstall from the final packaged source.
- [ ] Inspect the final package and the history being shared for private config, hostnames, and credentials. Ship source, docs, the public sample, and the test suite only (plus approved release metadata).
 - [ ] Verify the README source link and review the release notes. Publish only after the maintainer approves the destination and exact contents. If a release unintentionally shares data or breaks normal login, stop distributing that version, advise users to switch back to plain `ssh`, and publish a fix after re-testing.
