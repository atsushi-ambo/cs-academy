# Inspect an SSH login

These optional commands run in your own terminal. They are not graded. Use a practice VM you manage.
The example name and port describe a sample setup. Replace them with your VM and its SSH port.

## Inspect the effective settings

```sh
ssh -G -p 2222 -l reader library.example
```

Find the lines `user reader` and `port 2222` for these sample arguments. This check needs no connection.

## Check identity and run one command

At a trusted VM console, ask the VM owner to confirm the active host key.
For an Ed25519 host key at the default Linux path, the console command below prints its fingerprint.

```sh
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

From your client, use a practice account that already has your public key.
Replace ~/.ssh/library_lab with the path to the matching private key on your client.

```sh
ssh -F /dev/null -p 2222 -o IdentityFile=~/.ssh/library_lab \
    -o IdentitiesOnly=yes -o PreferredAuthentications=publickey \
    -o StrictHostKeyChecking=ask reader@library.example whoami
```

This command skips SSH config files and selects the lab key. It tries only public-key login.
If the local key is locked, SSH may ask for the key's passphrase.

A first connection may ask you to accept a new host key. Compare its fingerprint with the console before accepting.
Stop on a mismatch or changed-key warning. Check the VM's history with its owner.
After a successful login, look for `reader` or your chosen practice account name.

## Check your notes
- Record the expected account and port.
- Write down where you would verify a changed key.
- Keep private keys and real host details out of shared notes.
