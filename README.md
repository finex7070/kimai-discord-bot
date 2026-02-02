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

### 1. Clone and Deploy

```bash
git clone https://github.com/finex7070/kimai-discord-bot.git # or your fork
cd kimai-discord-bot
# Edit the docker-compose.yml file
docker compose up -d
```

---

## Environment Variables

| Variable                  | Description                                     | Required | Default                                               |
|---------------------------|-------------------------------------------------|----------|-------------------------------------------------------|
| `KIMAI_API_URL`           | Base URL of the Kimai API                       | yes      | https://kimai.example.com/api                         |
| `KIMAI_API_KEY`           | Kimai API Key (Profile -> API Access)           | yes      | changeme                                              |
| `DISCORD_WEBHOOK_URL`     | Discord Webhook URL                             | yes      | https://discord.com/api/webhooks/your-webhook-id      |
| `SKIP_VERIFY_CERTIFICATE` | Skip ssl certificate verification               | no       | false                                                 |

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
