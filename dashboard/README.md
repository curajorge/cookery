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

## Activity strip

The gold strip makes a twelve-second sweep. It is a muted H.264 loop without an audio track. The server embeds it directly into the display, so the open page can keep playing if the network drops. Gray indicates stale network data. Select Play activity strip only if autoplay is blocked. The server logs playback position, loops and frame count locally. These establish playback, not whether the TV will keep its panel on.

Playback pauses while hidden and ends after all tasks are checked or at the session deadline, whichever comes first. The default deadline is six hours after server start. Set CHEF_UNTIL to an absolute Unix time in seconds before starting to use a different end time. Close the tab to end the display early. Regenerate the supplied clip with Python and FFmpeg using `python3 activity.py` if needed.
