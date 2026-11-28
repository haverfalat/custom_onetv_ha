# Custom OneTV for Home Assistant

Home Assistant integration for **Custom OneTV** (`hu.custom.onetv`) + **Channel 1224** looping media backend (`10.0.0.9:3224`).

## Features
- **Automatic mDNS / DHCP Discovery**: Automatically discovers the Android TV on your LAN and updates the IP address if DHCP changes it, keeping all entities intact.
- **Full Media Player (`media_player.custom_onetv_tv`)**:
  - Live channel logos & Channel 1224 thumbnails
  - Current & next program metadata
  - Channel source selector (all Telekom channels + `1224`)
  - Built-in Media Browser (browse all channels with logos and Channel 1224 videos with thumbnails)
  - Play / Pause, Channel Up / Down, Volume Set / Step / Mute
- **Selectors (`select.*`)**: Channel, Channel 1224 Video, TV UI Overlay (`none`, `info`, `channels`, `epg`, `selector`, `debug`)
- **Switches (`switch.*`)**: Christmas Mode (`1224`), 1224 Custom Audio Stream, 1224 Mute Clip Audio, Stats for Nerds HUD (`1337`)
- **Buttons (`button.*`)**: Back, Channel Up/Down, Seek `-30s`/`+30s`, Jump to Live, Reload Channels & EPG, Release DRM Session, Reconnect 1224 Audio/WS
- **Sensors (`sensor.*`)**: Current Channel, Current Program, Next Program, Video Resolution/FPS, Bitrate, Buffer (ms), Dropped Frames, 1224 Audio Status
- **Services**:
  - `custom_onetv.notify` — Display an OSD notification banner on the TV
  - `custom_onetv.add_1224_video` — Queue a YouTube URL to the Channel 1224 backend

## Installation via HACS
1. Open **HACS** → **Integrations** → **⋮** → **Custom repositories**.
2. Add `https://github.com/haverfalat/custom_onetv_ha` with category **Integration**.
3. Install **Custom OneTV** and restart Home Assistant.
4. Go to **Settings → Devices & Services → Add Integration → Custom OneTV** (or accept the auto-discovered device).
