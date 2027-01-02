# Run your applications with RMT, without Docker

RMT starts, stops, restarts and checks ordinary applications on your own
computer. They run as normal systemd **user services**: no container engine
and no administrator rights. Made for Pop!_OS and Ubuntu.

```bash
tools/apps/rmt-apps.sh            # start RMT; Ctrl+C stops it
tools/apps/rmt-apps.sh key        # show the access key for the page
tools/apps/rmt-apps.sh install    # run it in the background, also after a restart
tools/apps/rmt-apps.sh uninstall  # stop running it in the background
```

Then open <http://127.0.0.1:18800/apps/ui>. The page is in Arabic and English.
Stopping RMT does not stop your applications.

**Needs:** Python 3.12 or newer (Pop!_OS 24.04 has it; 22.04 does not), and
the application already installed as a user service for the *same* user that
runs RMT.

## Add an application

The first run creates `~/.config/rmt/apps.toml`. Each application is a few lines:

```toml
[apps.parlez]
name = "Parlez"
unit = "parlez.service"
health_url = "http://127.0.0.1:3200/api/health"
url = "http://127.0.0.1:3200/"
backup_unit = "parlez-backup.service"                 # optional
backup_files = "~/parlez-backups/parlez_live-*.dump"  # optional
```

`health_url` must be on this computer and answer when the application works.
Use an address that also checks the application's database, if it has one: a
login page often opens without it. An application can name what is wrong by
answering with an error status and `{"problem": "database"}`.

Run `install` again after a change (or restart RMT, if you start it by hand).
An invalid file is refused with the reason.

## What each state means

| State | Meaning |
|---|---|
| Running | The service is up **and** the application answers |
| Open but not responding | The service is up, the application does not answer |
| Stopped / Stopped by an error | The service is down |
| Not installed / Could not check | RMT refuses to act |

When an application is down, the page says why in plain words, for example
"A program it needs is missing on this computer: /usr/bin/node".

It also warns when an application will not start by itself after a restart,
when its last backup failed, and when its newest backup is over 48 hours old
(the last two only if you set `backup_unit` and `backup_files`).

Every button goes through RMT's governed path: checked against the list,
recorded, run, then compared with what is really happening. "Done" appears
only when that check passed.

## Before a big system upgrade

Moving to a new Pop!_OS or Ubuntu release can remove programs that came from
other sources, such as Node.js, PostgreSQL or Tailscale. Make a backup first.
Afterwards open the RMT page: it shows what is missing.

## Limits

- Only applications in the file can be touched, and only on this computer.
- RMT does not install or update applications, or manage their databases, yet.
- An operator's click is the approval; nothing is held for a second person.
- To keep a service running after you log out: `loginctl enable-linger`.

## Remove it

Run `tools/apps/rmt-apps.sh uninstall`, then delete `~/.config/rmt` and `~/.local/share/rmt`. The second holds the records
of past actions.
