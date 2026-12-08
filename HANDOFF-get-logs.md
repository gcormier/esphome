# Handoff: test `get_logs` (esphome_get_logs) on bay

## Status

Tested on bay (all 8 cases plus MQTT pass). One bug found and fixed in a second commit: `[S]` state lines filled `connection`; the tool now passes `no_states`.


- Code: branch `mcp-get-logs` on https://github.com/gcormier/device-builder (one commit, "Add get_logs MCP tool", on top of upstream main 924c2b9).
- Tested so far: unit tests (17 new, 1453 MCP/devices total pass), ruff/mypy/codespell/pre-commit, and a fake log subprocess run through the real `stream_subprocess` path (filters, `max_lines` early stop, duration timeout, child process killed).
- NOT tested: against a real ESPHome install or a real device. That is what this handoff is for.
- Upstream PR to esphome/device-builder: not opened yet. Open it only after this test passes.

## What the tool does

`get_logs` runs the dashboard's `devices/logs` stream (`esphome logs <config> --device OTA`), stops after `duration` seconds, after `max_lines` matching lines, or when the CLI exits, and kills the subprocess.

Arguments: `configuration` (required), `duration` (1 to 300, default 8, counted from the call), `max_lines`, `tail_lines` (default 50), `level` (ERROR, WARN, INFO, CONFIG, DEBUG, VERBOSE, VERY_VERBOSE: that level and more severe), `tags` (case ignored), `port` (default OTA).

Reply: `{configuration, stopped, exit_code, device_lines, matched, output, truncated, connection}`. `stopped` is `duration`, `max_lines` or `exited`. `connection` holds the CLI's own lines (connecting, errors).

Files: `esphome_device_builder/api/mcp/device_logs.py` (new), `esphome_device_builder/api/mcp/__init__.py` (one import), `tests/api/test_mcp_device_logs.py`, `docs/API.md`.

## Plan: throwaway second dashboard on port 6053

Do not touch the live `esphome` container (port 6052, which agentgateway uses). Run a second container from the same image with a copy of the config, install the branch into it, and call its MCP endpoint with curl. Two dashboards must not share `/docker/esphome`, since both write state there.

Target device for the midea check: `air-conditioner-88d47f.yaml` (esp8266, 192.168.1.111, online, API unencrypted). Good second device: `co2buddy.yaml` (esp32-c3). MQTT-only device for the `connection`/MQTT path: `humitemp-garage.yaml`.

### 1. Copy the config (skip build dirs, they are large)

```bash
sudo rsync -a --exclude .esphome /docker/esphome/ /tmp/esphome-logtest/
```

### 2. Start the test container

```bash
docker run -d --name esphome-logtest --network bay_default -p 6053:6052 -e TZ=America/Toronto -v /tmp/esphome-logtest:/config ghcr.io/esphome/esphome
```

### 3. Install the branch into it

Check how device-builder is installed first:

```bash
docker exec esphome-logtest sh -c 'pip show esphome-device-builder || uv pip show esphome-device-builder'
```

Then install the branch over it (zip URL, so the image needs no git):

```bash
docker exec esphome-logtest pip install --no-deps --force-reinstall https://github.com/gcormier/device-builder/archive/refs/heads/mcp-get-logs.zip
```

If `pip` is missing, use `uv pip install --system --no-deps --force-reinstall <same URL>`. `--no-deps` keeps the image's pinned frontend and esphome. Also install the frontend the branch pins: `esphome-device-builder-frontend==0.1.402`.

```bash
docker restart esphome-logtest
```

### 4. Confirm the tool is listed

```bash
curl -s http://192.168.1.33:6053/api/mcp -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | python3 -c 'import json,sys; print([t["name"] for t in json.load(sys.stdin)["result"]["tools"]])'
```

`get_logs` must be in the list.

### 5. Test cases

Helper (prints the tool's JSON reply):

```bash
logs() { curl -s http://192.168.1.33:6053/api/mcp -H 'Content-Type: application/json' -d "{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"tools/call\",\"params\":{\"name\":\"get_logs\",\"arguments\":$1}}" | python3 -c 'import json,sys; r=json.load(sys.stdin)["result"]; print("isError:", r["isError"]); t=r["content"][0]["text"]; print(json.dumps(json.loads(t), indent=1) if not r["isError"] else t)'; }
```

| # | Call | Expect |
|---|---|---|
| 1 | `logs '{"configuration":"air-conditioner-88d47f.yaml","duration":20}'` | `stopped: duration`, `connection` shows "Successfully connected", `output` has device lines with `[L][tag:n]` headers, no ANSI codes |
| 2 | `logs '{"configuration":"air-conditioner-88d47f.yaml","duration":60,"tags":["AirConditioner","StatusData"]}'` | only those tags in `output` (the real midea use case: power and status frames accepted) |
| 3 | `logs '{"configuration":"air-conditioner-88d47f.yaml","duration":30,"level":"WARN"}'` | only `[W]` / `[E]` lines |
| 4 | `logs '{"configuration":"air-conditioner-88d47f.yaml","duration":120,"max_lines":5}'` | returns well before 120 s, `stopped: max_lines`, 5 lines |
| 5 | `logs '{"configuration":"apollo-mtr-1-b3d218.yaml","duration":15}'` (offline device) | `stopped: duration`, empty `output`, `connection` shows the CLI's connect failures |
| 6 | `logs '{"configuration":"nope.yaml"}'` | `isError: true`, `not_found: ...` |
| 7 | `logs '{"configuration":"secrets.yaml"}'` | `isError: true`, `invalid_args: ...` |
| 8 | `logs '{"configuration":"co2buddy.yaml","duration":15,"tail_lines":3}'` | 3 lines, `truncated: true` |

After each of 1, 4 and 5, confirm no `esphome logs` process is left behind:

```bash
docker exec esphome-logtest sh -c 'for f in /proc/[0-9]*/cmdline; do tr "\0" " " < $f | grep -q "esphome.* logs " && echo $f; done; echo done'
```

Also check the MCP call doesn't block the dashboard: while test 4 runs, open http://192.168.1.33:6053 and confirm the UI responds.

Things worth noting for the PR if they show up:
- the exact `connection` lines `esphome logs` prints in dashboard mode (are colour escapes fully stripped?),
- whether the esp8266's connect time eats most of the default 8 s,
- whether multi-line CONFIG dumps parse as device lines (each continuation line should carry its own header).

### 6. Optional: through agentgateway

Only if direct tests pass. Temporarily point the gateway's `esphome` target in `/docker/agentgateway/config.yaml` at `http://192.168.1.33:6053/api/mcp`, (it hot-reloads). agentgateway cuts upstream calls at 10 s unless the target sets `policies: {http: {requestTimeout: 330s}}`.

Call `esphome_get_logs` from a Claude session with `duration` 60 to see whether the gateway has a per-request timeout shorter than that. Point it back at 6052 afterwards.

### 7. Clean up

```bash
docker rm -f esphome-logtest
```

```bash
sudo rm -rf /tmp/esphome-logtest
```

## If something needs fixing

Clone https://github.com/gcormier/device-builder, check out `mcp-get-logs`, fix it, run `uv venv && uv pip install -e ".[test,esphome]"` then `.venv/bin/python -m pytest tests/api/test_mcp_device_logs.py`, commit (no Claude co-author trailer; the repo forbids it too), push, then redo step 3.

## After it passes

Open the PR `gcormier:mcp-get-logs` -> `esphome/device-builder:main` using `.github/PULL_REQUEST_TEMPLATE.md`, tick "New feature", label `new-feature`. The commit currently has gcormier@gmail.com as author email; switch to the GitHub noreply address first if wanted.
