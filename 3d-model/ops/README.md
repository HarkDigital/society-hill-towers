# philly3d.com — VPS operations

Everything in this directory is applied **by hand, by the owner**, on the lionspool VPS (`ssh lionspool-vps`, root; the box also serves harkpicks.com and thelionspool.com from the same nginx — a bad config test darkens all three, so `nginx -t` before every reload, no exceptions). Nothing here is applied automatically; `deploy_philly3d.sh` only ever touches `/var/www/philly3d` and `/var/www/philly3d-prev`.

| file | goes to | what it is |
|---|---|---|
| `philly3d.http.conf.example` | `/etc/nginx/conf.d/philly3d-http.conf` | http-scope pieces: the IP-free `beacon` log format, the `$philly3d_acao` origin map |
| `philly3d.vhost.example` | `/etc/nginx/sites-available/philly3d` | the three server blocks (80 → https, www → apex, apex) with every addition commented |
| `nginx-restart.conf` | `/etc/systemd/system/nginx.service.d/restart.conf` | nginx retries a failed start every 30 s forever |
| `uptime.md` | — | two-line external HEAD check with email alerting |
| `septa_bake.py` + `septa-bake.service` (loop; `septa-bake.timer` is the oneshot alternative) | `/opt/philly3d/`, `/etc/systemd/system/` | SEPTA TransitViewAll → `/var/www/philly3d/septa.json` every 10 s |
| `lightning_relay.py` + `lightning-relay.service` | retired from the server in Round 280 (Dec 3, 2026) | was the Blitzortung community MQTT relay → `/var/www/philly3d/lightning.json` every 2 s; kept here as the record (see Lightning relay below) |
| `ais_relay.py` + `ais-relay.service` | `/opt/philly3d/`, `/etc/systemd/system/` | one aisstream.io socket → `/var/www/philly3d/ais.json` every 4 s; the page's ships source (`SHIP_FEED`) again since Round 280, until a licensed source replaces it |
| `concerts_bake.py` + `concerts-bake.service` + `concerts-bake.timer` | `/opt/philly3d/`, `/etc/systemd/system/` | Ticketmaster Discovery API (Philadelphia music, 3 days) → `/var/www/philly3d/concerts.json` every 15 min; the key in `/etc/philly3d/concerts.env` |
| `closures_bake.py` + `closures-bake.service` + `closures-bake.timer` | `/opt/philly3d/`, `/etc/systemd/system/` | the Streets Department's closure permits and paving status (City ArcGIS, no key) → `/var/www/philly3d/closures.json` every 30 min |
| `amtrak_bake.py` + `amtrak-bake.service` (loop) | `/opt/philly3d/`, `/etc/systemd/system/` | the Amtrak trains near the city from Amtraker (no key, ODC-By) → `/var/www/philly3d/amtrak.json` every 30 s |
| `../deploy_philly3d.sh` | run from the laptop | tests → build → gzip gate → keep prev pair → `rsync --delay-updates` → live sha256 verify; `--rollback` |

## 1. Rebuild the VPS from scratch

Recorded facts (handoff.md Rounds 31, 39, Aug 27 incident): Ubuntu, nginx 1.24.0 from the distro (`gzip on` in nginx.conf, `gzip_types` commented out, so only text/html is compressed on the fly — the `.gz` twins matter), Python 3.12.3, no `websockets` module, no IPv6 egress, systemd-resolved at 127.0.0.53, certbot with the nginx plugin's `options-ssl-nginx.conf`.

1. **Packages:** `apt install nginx certbot python3` (python3-certbot-nginx is where `/etc/letsencrypt/options-ssl-nginx.conf` and `ssl-dhparams.pem` come from; install it even though issuance uses `--webroot`).
2. **Web root:** `mkdir -p /var/www/philly3d /var/www/philly3d-prev /var/cache/nginx/adsb`. Every file nginx serves must be **mode 644, world-readable** — the laptop checkout lives in CloudStorage where everything is mode 600 and `rsync -az` ships that faithfully; nginx then answers a site-wide 403 (Round 39 lost ten minutes to it). `deploy_philly3d.sh` stages into a temp dir and `chmod 644`s there because macOS openrsync has no `--chmod`; if you ever copy files any other way, `chmod 644 /var/www/philly3d/*` afterwards.
3. **Cache zone:** `/etc/nginx/conf.d/adsb_cache.conf` containing exactly
   `proxy_cache_path /var/cache/nginx/adsb levels=1 keys_zone=adsb_cache:1m max_size=10m inactive=60s use_temp_path=off;`
4. **http-scope snippet:** `philly3d.http.conf.example` → `/etc/nginx/conf.d/philly3d-http.conf`.
5. **Vhost:** `philly3d.vhost.example` → `/etc/nginx/sites-available/philly3d`, `ln -s /etc/nginx/sites-available/philly3d /etc/nginx/sites-enabled/philly3d`. Before the certificate exists, temporarily comment out the two `:443` server blocks (they reference `/etc/letsencrypt/live/philly3d.com/…` and `nginx -t` fails without it), `nginx -t && systemctl reload nginx`.
6. **Certificate** (as recorded — `certonly --webroot`, both names, renewal is scheduled by the certbot package's systemd timer and runs through the `:80` ACME location, which is why that path never redirects):
   `certbot certonly --webroot -w /var/www/philly3d -d philly3d.com -d www.philly3d.com`
   then restore the `:443` blocks, `nginx -t && systemctl reload nginx`. Check `systemctl list-timers certbot.timer`.
7. **gzip_static:** nothing to install — it is in the distro build. The page is served from `index.html.gz` (deploy builds it with `gzip -k9`); `gzip_static on` in `location = /` and `location /` makes nginx hand the `.gz` to any client that accepts gzip and the raw file to the rest. The same mechanism serves `septa.json.gz` / `ais.json.gz`.
8. **The `/adsb` resolver line and why `ipv6=off` is load-bearing.** A hostname written literally in `proxy_pass` is resolved once, when nginx loads the config. On Aug 27 unattended-upgrades restarted nginx while systemd-resolved was itself mid-upgrade; that one lookup failed, nginx refused to start, and all three sites were dark for nine hours. `resolver 127.0.0.53 valid=300s ipv6=off; set $adsb_host opendata.adsb.fi; proxy_pass https://$adsb_host/…;` defers DNS to request time: nginx always starts, and a resolver failure at worst 502s `/adsb` while `proxy_cache_use_stale` keeps serving the last 8 s copy. `ipv6=off` matters because the box has no IPv6 egress (`curl -6` dies) — with AAAA answers allowed nginx would pick an unreachable address and the proxy would strand. Do not "clean up" either line.
9. **Restart drop-in:** `mkdir -p /etc/systemd/system/nginx.service.d && cp nginx-restart.conf /etc/systemd/system/nginx.service.d/restart.conf && systemctl daemon-reload`.
10. **Deploy:** from the laptop, `3d-model/deploy_philly3d.sh` (needs the `lionspool-vps` ssh alias). It refuses to ship a proxyless or unbranded build, gates the gzip size, keeps the previous `index.html` + `.gz` in `/var/www/philly3d-prev`, and ends by proving the live site hashes to the local build. `deploy_philly3d.sh --rollback` puts the previous pair back and re-verifies.
11. **Feeds:** sections 3, 4 and 7 below.
12. **Uptime:** `uptime.md`.

## 2. Applying the nginx snippets

Always in this order, always with a test between steps:

```sh
cp -a /etc/nginx/sites-available/philly3d /root/philly3d.vhost.bak-$(date +%F)   # keep the live file
cp philly3d.http.conf.example /etc/nginx/conf.d/philly3d-http.conf
nginx -t                                   # must pass: the map and log_format are now defined
cp philly3d.vhost.example /etc/nginx/sites-available/philly3d   # or merge by hand — see the header comment
nginx -t                                   # must pass before ANY reload
systemctl reload nginx
curl -sI https://philly3d.com/ | grep -iE 'strict-transport|x-content-type|referrer-policy|cache-control|content-encoding'
curl -sI https://www.philly3d.com/ | head -3                              # 301 -> https://philly3d.com/
curl -sI -H 'Origin: https://harkdigital.github.io' https://philly3d.com/adsb | grep -i access-control   # echoes the origin
curl -sI -H 'Origin: https://evil.example' https://philly3d.com/adsb | grep -i access-control            # nothing
```

If `nginx -t` fails, `cp -a /root/philly3d.vhost.bak-… /etc/nginx/sites-available/philly3d` and test again — nginx keeps serving the old config until a reload that passes, so a failed test costs nothing as long as you never reload on red. Things to check against the live file before copying the example over it: the `ssl_dhparam` path (the example assumes certbot's `/etc/letsencrypt/ssl-dhparams.pem`), and that the `proxy_cache adsb_cache` zone name matches `conf.d/adsb_cache.conf`.

What each addition does is written above it in the example; in one line each: HSTS/nosniff/Referrer-Policy on every response (re-declared in every location that has its own `add_header`, because nginx does not inherit them once a location adds any header); `gzip_vary`; `Cache-Control: public, max-age=600, must-revalidate` on the page so a deploy is seen within ten minutes; `www` → apex 301; `/adsb` hides the upstream HSTS/NEL/Report-To/Cache-Control and answers ACAO only to philly3d.com and harkdigital.github.io; `/b` is an opt-in 204 beacon logged without addresses; `/septa.json` and `/ais.json` are static with `.gz` twins, `max-age=10`, ACAO `*`; dotfiles 404; `/concerts.json` the same with max-age=60 (Round 56).

## 3. SEPTA baker

Stdlib only. Every 10 s it fetches `https://www3.septa.org/api/TransitViewAll/index.php` (fallback `https://api.septa.org/api/…`, the page's `SEPTA_HOSTS`), keeps only the fields the page reads, and writes `/var/www/philly3d/septa.json` and `.gz` atomically (temp file, fsync, rename, mode 644). On any bad answer it logs and **keeps the previous file**; the page treats `t` older than 90 s as "baker down" and falls back to its own JSONP.

```sh
mkdir -p /opt/philly3d && cp septa_bake.py /opt/philly3d/ && chmod 755 /opt/philly3d/septa_bake.py
python3 /opt/philly3d/septa_bake.py --out /var/www/philly3d/septa.json && ls -l /var/www/philly3d/septa.json*   # one bake, by hand
cp septa-bake.service /etc/systemd/system/ && systemctl daemon-reload
systemctl enable --now septa-bake.service      # one --loop process; septa-bake.timer is the oneshot alternative
systemctl status septa-bake ; journalctl -u septa-bake -n 5
curl -s https://philly3d.com/septa.json | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["t"], sum(len(v) for v in d["routes"][0].values()), "vehicles")'
```

Shape written: `{"t": <unix seconds>, "routes": [ { "<routeId>": [ {"VehicleID","lat","lng","heading","timestamp","destination","late","next_stop_name"}, … ] } ]}` — upstream's structure with an added `t`, values untouched. Prefer one long-lived process? The service file's header explains the `--loop` variant.

## 4. AIS relay

Stdlib only — it speaks WebSocket itself (RFC 6455 over `ssl`), so **no `pip install` is needed** on the box (Python 3.12.3, no `websockets` module, and none required). Holds one `wss://stream.aisstream.io/v0/stream` connection with the page's exact subscription (bbox `[[39.80,-75.45],[40.08,-74.82]]`, `PositionReport` + `ShipStaticData`), keeps the fleet by MMSI, writes `/var/www/philly3d/ais.json` + `.gz` every 4 s, drops vessels unseen for 30 min, reconnects with jittered backoff 15 s → 4 min, never exits on its own.

```sh
cp ais_relay.py /opt/philly3d/ && chmod 755 /opt/philly3d/ais_relay.py
mkdir -p /etc/philly3d && printf 'AISSTREAM_KEY=%s\n' 'PASTE-KEY-HERE' > /etc/philly3d/ais.env && chmod 600 /etc/philly3d/ais.env
cp ais-relay.service /etc/systemd/system/ && systemctl daemon-reload
systemctl enable --now ais-relay.service
journalctl -u ais-relay -f            # "stream live" within a few seconds; "upstream says: Api Key Is Not Valid" means the key
curl -s https://philly3d.com/ais.json | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["t"]-d["src"], "s since upstream;", len(d["ships"]), "ships")'
```

Shape written: `{"t": <unix seconds of the write>, "src": <unix seconds of the last upstream message>, "ships": [ {"mmsi": int, "lat", "lon", "sog" (knots), "cog", "hdg" (0–359, 511 or null when unknown), "name" ("" unknown), "type" (AIS type int, 0 unknown), "len" (A+B m or null), "beam" (C+D m or null), "dest" ("" unknown), "nav" (int or null), "t" (unix seconds of that vessel's last position report)} ] }`. The page treats `t` older than 60 s as "relay down".

**The key is single-client.** An aisstream.io free key streams to one connection at a time. Until the page is switched to `/ais.json` it still carries the old key as a direct-WebSocket fallback, so an open browser tab and this relay will steal the stream from each other. Sequence: bring the relay up with the **current** key → switch the page to `/ais.json` and deploy → then rotate.

## 5. What the owner must do by hand

- **Rotate the aisstream.io key** in your aisstream.io account after the relay is live and the page no longer connects directly; put the new key in `/etc/philly3d/ais.env` and `systemctl restart ais-relay`. The old key is in every published copy of the page (by your earlier informed choice) and will keep being tried by cached copies until it is dead.
- **Decide on the beacon.** `location = /b` is installed but nothing calls it; the page only ever fires it if you opt in on the client side. Even then the log holds time, path and browser family — no addresses.
- **Apply every snippet above yourself** with `nginx -t` between steps; nothing in this directory is pushed to the box by any script.
- **Set up the uptime check** (`uptime.md`) — the alert email address is yours to choose.
- **Confirm the `ssl_dhparam` path and the `adsb_cache` zone name** against the live files before overwriting the vhost.
- **Install the nginx restart drop-in** (section 1, step 9) — it was deliberately left off the shared box until now.

## 6. Verification after everything is applied

```sh
nginx -t && systemctl status nginx --no-pager | head -5
systemctl show nginx -p Restart -p RestartUSec
curl -sI https://philly3d.com/ | grep -ciE 'strict-transport-security|x-content-type-options|referrer-policy'   # 3
curl -sI -H 'Accept-Encoding: gzip' https://philly3d.com/ | grep -iE 'content-encoding|vary|cache-control'
curl -sI https://philly3d.com/septa.json ; curl -sI https://philly3d.com/ais.json
curl -sI https://philly3d.com/b ; wc -l /var/log/nginx/philly3d_beacon.log
curl -sI https://philly3d.com/concerts.json | head -3   # 200 once section 7 is installed; a healthy quiet day still answers
```

## 7. Concerts baker (Round 56)

Stdlib only (Python 3.9+, `zoneinfo`). Every 15 minutes the timer runs one bake: the
Ticketmaster Discovery API's Music events within 12 km of City Hall from local midnight
today through three days, trimmed to what the page reads (name, artist, genre, venue with
its position, date, time, the 9 am show-day instant and the end instant as unix seconds,
status, ticket link, one 16:9 image url) and written to `/var/www/philly3d/concerts.json`
(+ `.gz` twin, atomic, 0644). The key is yours to get at developer.ticketmaster.com (a free
Discovery key, 5,000 calls a day; 96 bakes of up to four pages use about 100) and yours to
paste; it lives only in the env file below and is never logged (the baker logs paths and
status codes, never the URL).

```sh
cp concerts_bake.py /opt/philly3d/ && chmod 755 /opt/philly3d/concerts_bake.py
mkdir -p /etc/philly3d && printf 'TICKETMASTER_KEY=%s\n' 'PASTE-KEY-HERE' > /etc/philly3d/concerts.env && chmod 600 /etc/philly3d/concerts.env
python3 /opt/philly3d/concerts_bake.py --env-file /etc/philly3d/concerts.env --out /var/www/philly3d/concerts.json -v && ls -l /var/www/philly3d/concerts.json*   # one bake, by hand
cp concerts-bake.service concerts-bake.timer /etc/systemd/system/ && systemctl daemon-reload
systemctl enable --now concerts-bake.timer
systemctl list-timers concerts-bake.timer ; journalctl -u concerts-bake -n 5
curl -s https://philly3d.com/concerts.json | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["day"], len(d["events"]), "events")'
```

The page polls the file every 10 minutes while visible, treats a `t` older than 3 hours as
"baker down" (every placard drops, nothing lingers from a stopped baker) and stays silent
when the file is missing: there is no keyless fallback. On philly3d.com the fetch is
same-origin. The GitHub Pages copy needs the `location = /concerts.json` block in
`philly3d.vhost.example` (ACAO *, like the other feeds; a vhost edit, `nginx -t` between
steps, your go) before it shows any placard. A healthy baker on a quiet day writes
`"events": []`.

## 8. Closures baker (Round 79)

Stdlib only (Python 3.9+, `zoneinfo`), no key. Every 30 minutes the timer runs one bake: the
Streets Department's closure permits in force (StreetSmartPHL's closure segments with their
permit links, joined to LaneClosure_Master's addresses), grouped by city street segment with
the most restrictive occupancy of the permits that count (parking relaxations, dumpsters,
containers, loading zones and valet stands do not close a street), plus the paving season's
freshly paved and milled blocks and this week's milling and paving lists, written to
`/var/www/philly3d/closures.json` (+ `.gz` twin, atomic, 0644; about 2 MB raw, 300 KB
gzipped). A bake takes a few seconds and five requests.

```sh
cp closures_bake.py /opt/philly3d/ && chmod 755 /opt/philly3d/closures_bake.py
python3 /opt/philly3d/closures_bake.py --out /var/www/philly3d/closures.json -v && ls -l /var/www/philly3d/closures.json*   # one bake, by hand
cp closures-bake.service closures-bake.timer /etc/systemd/system/ && systemctl daemon-reload
systemctl enable --now closures-bake.timer
systemctl list-timers closures-bake.timer ; journalctl -u closures-bake -n 5
curl -s https://philly3d.com/closures.json | python3 -c 'import json,sys; d=json.load(sys.stdin); print(d["day"], len(d["closures"]), "closures,", len(d["paving"]), "paving")'
```

The page polls the file every 30 minutes while visible, treats a `t` older than 3 hours as
"baker down" (every barrel drops, nothing lingers from a stopped baker) and stays silent when
the file is missing. On philly3d.com the fetch is same-origin. The GitHub Pages copy needs the
`location = /closures.json` block in `philly3d.vhost.example` (ACAO *, like the other feeds; a
vhost edit, `nginx -t` between steps, your go) before it posts a barrel. Installed Sep 17,
2026 (timer and vhost block both live; the live file is captured in `philly3d.vhost.live`).

## 9. Amtrak baker (Round 80)

Stdlib only, no key. A loop (not a timer: 30 s is under systemd's timer accuracy) pulls the
Amtraker API every 30 seconds with `Accept-Encoding: gzip` and a User-Agent (Amtraker
refuses a call without one), keeps the Active trains inside a box about 11 km beyond the
model's, and writes their position, heading, speed, route, destination, next stop with its
lateness and the fix time to `/var/www/philly3d/amtrak.json` (+ `.gz` twin, atomic, 0644;
a few kilobytes). The upstream is 1.3 MB a pull for the whole country and refreshes about
once a minute, so two pulls a minute from one host is the floor it asks for, about 430 MB a
day of ingress. Amtraker's data is ODC-By 1.0: the page credits it in the credit line and
the About panel (the attribution is required, and prominent).

```sh
cp amtrak_bake.py /opt/philly3d/ && chmod 755 /opt/philly3d/amtrak_bake.py
python3 /opt/philly3d/amtrak_bake.py --out /var/www/philly3d/amtrak.json -v && ls -l /var/www/philly3d/amtrak.json*   # one bake, by hand
cp amtrak-bake.service /etc/systemd/system/ && systemctl daemon-reload
systemctl enable --now amtrak-bake.service
systemctl status amtrak-bake ; journalctl -u amtrak-bake -n 5
curl -s https://philly3d.com/amtrak.json | python3 -c 'import json,sys; d=json.load(sys.stdin); print(len(d["trains"]), "trains, fix age", round(d["t"]-d["src"]), "s")'
```

The page polls the file every 30 seconds while visible; a `t` older than 150 seconds is a
stopped baker, and the page then pulls Amtraker itself every 60 seconds (its CORS header
allows it) and retries the baked file every 5 minutes, so the trains keep running either
way. The GitHub Pages copy needs the `location = /amtrak.json` block in
`philly3d.vhost.example` (ACAO *) to read the baked file; without it, it rides the direct pull.
Installed Sep 17, 2026 (the loop service and the vhost block are live).

## 10. Lights baker (Round 81)

Stdlib only (Python 3.9+, `zoneinfo`), no key. Twice a day the timer runs one bake: BOMA
Philadelphia's Building Illumination Calendar (a Squarespace events collection read with
`?format=json`, every page, seven today, about 0.3 s apart) parsed to dated colour rows for the
skyline lights, written to `/var/www/philly3d/lights.json` (+ `.gz` twin, atomic, 0644; about
10 KB). Each row is a Philadelphia date range, the colours the title names (aliases folded, a
team or cause keyword when it names none) and the cleaned cause name; rows older than a year
are dropped. A bake takes a few seconds and seven requests. `bake_lights.py` imports
`fetch_lights.py`, so both scripts go to `/opt/philly3d/`.

```sh
cp fetch_lights.py bake_lights.py /opt/philly3d/ && chmod 755 /opt/philly3d/fetch_lights.py /opt/philly3d/bake_lights.py
python3 /opt/philly3d/bake_lights.py --fetch --out /var/www/philly3d/lights.json -v && ls -l /var/www/philly3d/lights.json*   # one bake, by hand
cp lights-bake.service lights-bake.timer /etc/systemd/system/ && systemctl daemon-reload
systemctl enable --now lights-bake.timer
systemctl list-timers lights-bake.timer ; journalctl -u lights-bake -n 5
curl -s https://philly3d.com/lights.json | python3 -c 'import json,sys; d=json.load(sys.stdin); print(len(d["rows"]), "rows")'
```

The page carries a built-in copy of the file from the last build and prefers the served copy
when its `t` is newer, so a missing or stale file is never a failure: the crowns fall back to
the built-in calendar (and a Philadelphia game day's team colour comes first either way, from
the scores, not from this file). On a dead feed the baker keeps the previous file and exits 1;
the timer tries again twelve hours on. The GitHub Pages copy needs the `location = /lights.json`
block in `philly3d.vhost.example` (ACAO *, max-age 600; a vhost edit, `nginx -t` between steps,
your go) to read the served copy; without it, it uses the built-in one.

## Lightning relay (retired in Round 280)

Retired from the server on Dec 3, 2026 at Mike's go: Round 279 moved the page's lightning to the weather's own
storm cue, and Blitzortung's terms bar commercial use, so nothing read the file but pages and app builds from before
Round 279, which now find `/lightning.json` answering 404 and draw no strikes. Done: `systemctl disable --now
lightning-relay`, the unit and `/opt/philly3d/lightning_relay.py` removed (copies in `/root/retired-r280/` on the
box), the `location = /lightning.json` block taken out of the vhost (the old file kept as
`/etc/nginx/sites-available/philly3d.bak-20261203`), `lightning.json` and its `.gz` deleted. Never install it again
without a licence that allows strike data in this product. What it did:

`lightning_relay.py` kept one MQTT subscription to the public Blitzortung relay
(`blitzortung.ha.sed.pl:1883`, the feed the Home Assistant integration uses; data
(c) Blitzortung.org contributors, personal and non-commercial use) and publishes
`lightning.json` (+ `.gz`) every 2 s: every strike inside 110 km of the towers for the
last 15 minutes, oldest first, plus `n10` (strikes in the last 10 min within 80 km) and
`nearest_km`. The page polled it every 4 s and draws a bolt at each new strike's real
position (clamped to the 55 km apron edge when farther), so the model shows the
region's lightning even when the storm is over New Jersey. Install as the unit's header
says; `location /` already serves the static file with `gzip_static`, and the `.example`
vhost adds an ACAO header for the GitHub Pages copy (the same block as `ais.json`).
