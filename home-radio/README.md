# Yappyverse Radio: home edition

A private radio station for your house and friends. Two parts:

| Part | What it plays | Where it runs |
|---|---|---|
| `dj-player/` | Your YouTube playlist, through YouTube's official player, with AI DJ voice drops and talk-to commands | Any browser (TV, laptop, phone) |
| AzuraCast (this repo) | MP3s you bought (Bandcamp, iTunes, Amazon) plus your own originals and voice drops | A computer at home, local network only |

Nothing here downloads from YouTube. No music files go into git: `home-radio/.gitignore` blocks them, because this repository is public.

## 1. DJ player (works today)

```bash
cd home-radio/dj-player
python3 server.py            # http://localhost:8080, or http://<LAN-IP>:8080 on the TV/phone
```

1. Open the page, paste your playlist link in Settings (gear, top right), press Load. It remembers it.
2. Talk to the DJ by typing, or press the mic in Chrome/Edge: `next`, `back`, `pause`, `play`, `shuffle on/off`, `louder`, `quieter`, `volume 40`, `track 7`, `what's playing`, `play something chill`, `say Good morning Seattle`.
3. DJ drops: the DJ talks over the start of a new song (music ducks to 25%) using your drop lines. Edit, add, or set every song / every 3 / off.
4. Keyboard: Space play/pause, arrows next/back.

Voice uses the browser's built-in voices: no keys, no cost. Ads play unless the YouTube account has Premium.

### Your AI agent controls it

`server.py` is a tiny bridge. Any agent (Hermes, Claude, a phone shortcut) can send the same commands:

```bash
curl -X POST localhost:8080/api/command -d '{"text":"next"}'
curl -X POST localhost:8080/api/command -d '{"text":"say Yappyverse Radio, 3 AM, Seattle"}'
curl localhost:8080/api/state      # now playing, up next, volume, shuffle
```

Set `RADIO_TOKEN=somesecret` before starting to require header `X-Radio-Token: somesecret`.

## 2. AzuraCast on a home computer

Needs Docker on Linux, macOS or Windows with WSL2, and about 2 GB RAM.

```bash
bash home-radio/install-azuracast.sh   # installs into ~/yappy-radio
```

Then open `http://<this-computer's-LAN-IP>` and:

1. Create the admin account and a station called **Yappyverse Radio**.
2. Station > Profile > Edit: turn **off** "Enable public pages" so only people with the login see it.
3. Media: drag in your music (or drop files into the station media folder over SFTP, port 2022). Add a playlist, set it to shuffle.
4. Listen on any device in the house at the station's stream URL (shown on the station profile).

Keep it home-only: do **not** forward ports 80/443/8000+ on your router. Friends listen when they are on your Wi-Fi.

## 3. Let your agent control it

AzuraCast has a REST API. Create an API key (top-right menu > My API Keys) and give it to the agent through the secrets vault, never in this repo.

| Action | Call |
|---|---|
| Skip song | `POST /api/station/{id}/backend/skip` |
| List songs fans can request | `GET /api/station/{id}/requests` |
| Request a song | `POST /api/station/{id}/request/{request_id}` (the `request_id` from the list) |
| Upload a file | `POST /api/station/{id}/files` |

Send the key as header `X-API-Key: <key>`.

## Before it goes public

Private home listening is fine. Streaming to the public needs licenses for every non-owned track (SoundExchange for recordings, ASCAP/BMI/SESAC for songs). Owned originals need none of that. AzuraCast is AGPL-3.0: if you run a modified version for the public, keep the source public, as this repo already is.
