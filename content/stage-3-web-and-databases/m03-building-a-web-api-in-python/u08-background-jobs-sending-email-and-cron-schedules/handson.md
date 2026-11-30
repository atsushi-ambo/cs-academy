# At home: read a cron table and run its command

On macOS or a Unix-like system, run this read-only command.

```sh
crontab -l
```

It prints your user crontab, or reports that you have none. Leave that table as it is.
Read this example as a practice line. The first five fields choose when and the rest is the command.

```text
*/15 9 * * * /usr/bin/printf 'digest ready\n'
```

This means 09:00, 09:15, 09:30, and 09:45 each day in the scheduler's local time.
Test just the command in a small shell environment. env -i clears the inherited settings.
An absolute path selects printf without relying on the shell's program search path.

```sh
env -i /bin/sh -c "/usr/bin/printf 'digest ready\n'"
```

Expect digest ready on one line. Swap the first two cron fields on paper.
Now minute 9 matches, and hour */15 matches 00 and 15. The shell command still prints the same text.
Write down the output and the two new run times. This example prints a fake delivery message.

To see what a worker can build, save this as digest.py in a scratch folder. Run python3 digest.py.

~~~python
from email.message import EmailMessage

message = EmailMessage()
message["From"] = "repairs@example.invalid"
message["To"] = "ops@example.invalid"
message["Subject"] = "Daily repair digest"
message.set_content("Two repairs are open.")
print(message["Subject"])
print(message.get_content().strip())
~~~

Expect Daily repair digest and Two repairs are open. on separate lines.
The script builds a message locally. A real worker would give that message to an email provider.
