# Kimai Discord Bot

A lightweight Kimai Discord Bot built with Python and Docker.

Created by Jan Hüls "finex7070" StickyStoneStudio GmbH 🚀

---

## Features

- 📆 Automatic posting of Absences from Kimai for the current day to a Discord channel
- 📈 Built-in `/metrics` endpoint for Prometheus / Grafana monitoring
- 🐳 Dockerized for fast, reproducible deployment

---

## Getting Started

### 1. Deploy

The image `ghcr.io/finex7070/kimai-discord-bot:<version>` is built by GitHub Actions for every tag
`vX.Y.Z` (`.github/workflows/ci.yml`, also tagged `latest`).

```bash
curl -O https://raw.githubusercontent.com/finex7070/kimai-discord-bot/main/docker-compose.yml
# Edit the docker-compose.yml file
docker compose up -d
```

Local build: `docker build -t kimai-discord-bot .`

---

## Environment Variables

| Variable                  | Description                                     | Required | Default                                               |
|---------------------------|-------------------------------------------------|----------|-------------------------------------------------------|
| `KIMAI_API_URL`           | Base URL of the Kimai API                       | yes      | https://kimai.example.com/api                         |
| `KIMAI_API_KEY`           | Kimai API Key (Profile -> API Access)           | yes      | changeme                                              |
| `DISCORD_WEBHOOK_URL`     | Discord Webhook URL                             | yes      | https://discord.com/api/webhooks/your-webhook-id      |
| `CRON_SCHEDULE`           | Cron schedule in Linux crontab format           | no       | `30 8 * * *` (every day at 08:30)                     |
| `SKIP_VERIFY_CERTIFICATE` | Skip ssl certificate verification               | no       | false                                                 |

### Cron Schedule Format

The `CRON_SCHEDULE` variable uses the standard Linux crontab format:

```
┌───────────── minute (0 - 59)
│ ┌───────────── hour (0 - 23)
│ │ ┌───────────── day of month (1 - 31)
│ │ │ ┌───────────── month (1 - 12)
│ │ │ │ ┌───────────── day of week (0 - 6) (Sunday to Saturday)
│ │ │ │ │
│ │ │ │ │
* * * * *
```

**Examples:**
- `30 8 * * *` - Every day at 08:30
- `0 9 * * 1-5` - Every weekday (Monday to Friday) at 09:00
- `0 * * * *` - Every hour
- `*/15 * * * *` - Every 15 minutes
- `0 0 1 * *` - First day of every month at 00:00

---

## API Endpoints

| Path                      | Method(s)                      | Description                                |
|---------------------------|--------------------------------|--------------------------------------------|
| `/healthz`                | `GET`                          | Healthcheck endpoint                       |
| `/metrics`                | `GET`                          | Prometheus metrics (for Grafana)           |

---

## How It Works

1. Discovery: The bot fetches absences from Kimai for the current day.
2. Posting: It posts these absences to the configured Discord webhook.

---

## Requirements

- ⏱️ Kimai + [Kiami Working hours, vacation, sickness, public holidays Plugin](https://www.kimai.org/store/controlling.html)
- 🐳 Docker + Docker Compose
- 🔐 A valid Kimai API key
- 🗣️ A Discord Webhook URL

---

## Monitoring

Export metrics to Prometheus:

```text
GET /metrics
```

Sample output:
```text
# HELP absences_posted_total Number of absences posted to Discord
# TYPE absences_posted_total gauge
absences_total 45.0
# HELP errors_total Total number of errors encountered during posting absences to Discord
# TYPE errors_total counter
errors_total 0.0
```

---

## License

GNU Affero General Public License v3.0 (AGPLv3)

This project is open-source and available under the AGPLv3 license.

- ✅ Commercial Use: You are free to use this software for commercial purposes (e.g., hosting for clients).
- ✅ Modification: You are free to modify the code to suit your needs.
- 🔄 Copyleft: If you modify the software and make it available to others (including as a hosted service / SaaS), you must release your modifications under the same AGPLv3 license. Closed-source proprietary forks are not allowed.

See the LICENSE file for full details.

---

> Made with ❤️ by Jan Hüls "finex7070" [StickyStoneStudio GmbH](https://www.stickystonestudio.com)
