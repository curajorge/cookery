# Christmas Eve kitchen board

[Recipe](../recipes/2026-12-24-christmas-eve-for-two.md) · [Task order and planned times](plan.js)

The recipe specifies two diners and four portions of beef. The board keeps that recipe's weights. Later individual assignments and the 1 cm dice are suggestions. Time labels use Miami afternoon time. Nothing auto-completes or starts a timer.

## Start on a trusted home network

Use Python 3 and qrencode. Set CHEF_HOST to the laptop's private IPv4 address, CHEF_TV to the television's, and CHEF_LAN to the private subnet in CIDR notation. Keep runtime files outside the checkout.

```sh
export CHEF_DATA="$(mktemp -d)"
python3 server.py
```

Use the same CHEF_DATA for a restart or a second terminal. Open the address in the runtime file named url once on the TV. Allow inbound TCP 8080 only from that TV and optional controller phone on the home interface. No port forwarding. The server does not configure the firewall, perform TV pairing or send remote commands.

The display polls every 1.8 seconds. Only a changed display or plan revision reloads the page. Leave it open during network interruptions. It keeps the last received state and counts down locally. It reconciles with the laptop on reconnect. Closing the browser or putting the TV to sleep can interrupt the display. Timers are visual only.

## Control from the laptop

Run from this directory with the same CHEF_DATA. The CLI and paired phone use the same local server. Chat instructions require an operator with terminal access to issue these commands. No ChatGPT sync runs in the background.

```sh
python3 chef.py
python3 chef.py task 0 done
python3 chef.py task 0 open
python3 chef.py note 1 "Carrots diced"
python3 chef.py note 1 ""
python3 chef.py start Sear 270
python3 chef.py pause Sear
python3 chef.py resume Sear
python3 chef.py clear Sear
```

Task IDs follow plan.js from zero. In order, they cover sear, vegetables, build braise, cover, squash, dough, crab filling, squash filling, shape, probe, cauliflower, pasta water, first course and main. Shared tasks advance both columns. Notes use 0 for Jorge and 1 for Regina. Use seconds for timers, up to four names of 16 characters each. Starting the same name replaces its timer.

## Optional phone

Scan pair.png from the private runtime directory on the same trusted Wi-Fi. The phone can dictate into either note field and tap Save. The QR contains a bearer credential in the URL fragment. Keep it private. Local HTTP is unencrypted. Stop the server and rotate the key before restarting if the link is shared accidentally. Keep the QR, key, state and device details out of git. Stop with Ctrl+C and retire any temporary firewall rule after dinner.

## Screen sleep

The display requests a session-only screen wake lock on visible pages when the browser exposes the API in a secure context and permission is already granted. It never prompts. On return to the page, the board refreshes state, updates countdowns and checks the lock again. The LAN HTTP page on the tested LG browser reported an insecure context and no wake-lock API. If the screen saver appears, use the remote to return to the open page. Leave panel protections enabled.

Local render logs show page visibility, secure-context status, API availability and lock state at page events and every 30 seconds. A visible page does not prove that the panel is lit. A missing heartbeat alone cannot distinguish a suspended browser from a network outage.

## Cookery for LG webOS

The normal browser board uses a near-black background. Every 45 seconds the entire sheet shifts, the prep rows trade places and the header, timers and service notes move. These measures vary pixel exposure without changing TV settings. The previous narrow video strip did not prevent the C3 screensaver and has been retired.

The separate app uses a local 24-second silent moving background behind a transparent live board. It requests LG's [Type 2 screensaver policy](https://webostv.developer.lge.com/develop/guides/screensaver) for video with UI. LG controls dimming and screensaver behavior. No Gallery mode, simulated input or panel setting changes. Full-screen video recognition and long-term display behavior require testing on the target TV.

With the server running and CHEF_HOST set as above, run `bash package.sh` in this directory with Python, ImageMagick, FFmpeg and the webOS CLI installed. The temporary build includes the laptop address, so keep it private. Rebuild if the laptop address changes. Keep the server reachable from the TV. The app retries while connecting and pauses playback when hidden, when service is complete, or at the session deadline.

Use the Developer Mode app on the TV to check the session and pair through the LG CLI. Verify the target model with `ares-device -d lg-c3 -i`. Check `ares-install -d lg-c3 -l` for an existing com.curajorge.cookery.board before installing. For a fresh install use `ares-install -d lg-c3 PATH_TO_IPK` then `ares-launch -d lg-c3 com.curajorge.cookery.board`. Check the laptop log for the TV's render receipt and shift reports with app=1. The package does not contain the controller credential or dinner state.

## Live TV stream

For the browser TV feed, set CHEF_UNTIL to the same Unix deadline in both shells and use the same private CHEF_DATA. Start server.py, then run `node stream.cjs` with playwright-core available to Node, Chromium installed (override CHROMIUM if needed) and FFmpeg on PATH. Open the server root on the TV after live.m3u8 appears. Select Full screen on the TV to expand the video. The ordinary HTML board remains available at /?source.

The encoder renders only the dashboard in a dedicated headless page at 1920 × 1080. It samples four frames per second and outputs silent 24 fps H.264 in rolling one-second HLS segments in the private runtime directory. Expect several seconds of latency for timers and task changes. The TV falls back to live HTML if media fails. Stop the encoder with Ctrl+C or let it reach the deadline. Use a fresh runtime directory for a new dinner. Playback telemetry verifies progress, not long-term screensaver behavior.

### Hands-free changes

For streaming, set CHEF_PLAYER_REV to the existing TV player's numeric revision before starting the server. The TV keeps that revision while the laptop renderer reloads on layout changes. Tasks, notes and timers update through normal polling. The beef sheet remains until all four braise tasks are checked. The renderer acknowledges each change after drawing. Save server stdout to a private log and run `python3 receipt.py PATH_TO_LOG` to correlate those receipts with TV segment requests and playback time. Use a fresh log for each streaming session. Estimates assume one-second segments and a continuous player timeline. They do not confirm what is on the physical panel.

Updated player code checks for stalls and tries seeking toward the live edge before falling back to HTML. A pinned player only receives new player code on its next load.
