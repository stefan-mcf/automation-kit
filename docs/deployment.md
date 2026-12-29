# Wheel and Docker checks

The command line, HTTP API and MCP server read workflows from the installed package. An editable install can hide a missing file in a distribution because the source tree is still present. The [CI workflow](../.github/workflows/ci.yml) checks the wheel and the running container separately.

## Install outside the checkout

Start in the repository root with Python 3.11 or later. This Bash or Zsh example builds a wheel and installs it in a temporary directory.

```bash
(
  set -e
  tmp=$(mktemp -d)
  python -m pip wheel . \
    --no-deps -w "$tmp"
  cd "$tmp"
  python -m venv env
  source env/bin/activate
  pip install ./*.whl
  auto-kit validate-all
  auto-kit mcp-validate
  auto-kit run \
    patterns/csv-to-crm
)
```

Expect seven valid patterns, six registered capabilities across nine sectors and a passing CSV comparison. The subshell leaves your current environment unchanged. The temporary directory retains the wheel and environment for inspection.

## Test the image

From the repository root, use Docker with Compose v2. Building the [image](../Dockerfile) downloads dependencies. The two subsequent commands disable container networking during validation.

```bash
docker compose config -q
docker compose build
image=automation-kit:local
docker run --rm \
  --network none \
  "$image" validate-all
docker run --rm \
  --network none \
  "$image" mcp-validate
```

## Run the local API

[Compose](../docker-compose.yml) starts Uvicorn in place of the CLI. It publishes port 8000 on `127.0.0.1` and sets `AUTO_KIT_USE_LIVE_SERVICES` to `false`.

```bash
docker compose up --wait
base=http://127.0.0.1:8000
api=$base/patterns
curl -fsS "$base/health"
curl -fsS "$api"
curl -fsS --json '{}' \
  "$api/csv-to-crm/run"
docker compose down
```

The example uses curl 7.82 or later. The [API guide](api.md) describes the JSON response.

| Check | Expected result |
| :--- | :--- |
| **Process** | `/health` returns `ok` even if workflow data is missing. |
| **Catalogue** | The Compose health check polls `/patterns` until it lists seven entries. |
| **Execution** | The CSV request returns `passed`, five mock contacts and a duplicate count of one. |

CI also checks that the enabled names are exactly `csv-to-crm`, `lead-enrichment` and `webhook-router`. The local service provides no authentication or persistent CRM storage.
