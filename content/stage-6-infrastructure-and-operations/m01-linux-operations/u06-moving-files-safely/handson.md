# Transfer and verify a sample

This optional lab is ungraded. Use a practice account on a VM you control.
Use an already verified host key. Replace the account, host, and port with your own values.

## Upload a temporary copy

Create a private directory under the remote account. Stop if the directory already exists.
Pick a fresh name and use it in every command that follows.

```sh
ssh -p 2222 -o StrictHostKeyChecking=yes reader@lab.example 'mkdir -m 700 transfer-lab'
```

Continue only after the remote directory is created. The next block needs a fresh local directory too.

```sh
lab=$(mktemp -d) &&
    cd "$lab" &&
    printf 'count=12\n' > count.txt &&
    scp -P 2222 -o StrictHostKeyChecking=yes count.txt reader@lab.example:transfer-lab/count.txt.part &&
    sftp -P 2222 -o StrictHostKeyChecking=yes reader@lab.example
```

Each `&&` runs the next command only after the previous one succeeds. Stop if setup or upload fails.

At the sftp prompt, try these commands. The local directory is the one created above.

```text
pwd
lpwd
cd transfer-lab
ls
get count.txt.part check.txt
bye
```

Expect `count.txt.part` in the remote listing and `check.txt` in your temporary local directory.

## Compare the downloaded bytes

On a Mac, use:

```sh
shasum -a 256 count.txt check.txt
```

On Linux, use `sha256sum count.txt check.txt` instead. Expect two matching digests.
Change a byte in the local check.txt and compare again. Expect different digests.
That local edit does not change the verified remote copy.

## Publish the verified copy

As the sole writer in this fresh directory, reconnect with the same sftp command.
After `cd transfer-lab`, confirm the expected temporary file is the only entry.
Then run `rename count.txt.part count.txt`, followed by `ls` and `bye`.
Expect the final name to be listed. If it already exists before rename, stop.

## Check your notes
- State which name lived on which machine after get.
- Explain the digest match and the difference after your local edit.
- Record when another process may begin reading the final name.
