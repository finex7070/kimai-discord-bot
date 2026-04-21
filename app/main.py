#!/usr/bin/env python3
#########################################################################################################################################################################
#
# Created by: Jan Hüls "finex7070" StickyStoneStudio GmbH
#
# Script: main.py
#
# Description:
# - Automatic posting of Absences from Kimai for the current day to a Discord channel
# - Built-in `/metrics` endpoint for Prometheus / Grafana monitoring
# - Dockerized for fast, reproducible deployment
#
# Notes:
# - Expects environment variables for API keys and configuration.
#
# License:
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
#########################################################################################################################################################################

import os, httpx, asyncio
from zoneinfo import ZoneInfo
from dotenv import load_dotenv
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime, date
from fastapi import FastAPI, Response
from contextlib import asynccontextmanager
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from prometheus_client import Gauge, Counter, generate_latest, CONTENT_TYPE_LATEST

# --- Environment Variables ---
load_dotenv()

def get_env_bool(var_name, default=False) -> bool:
    val = os.getenv(var_name, str(default)).lower()
    
    return val in ('true', '1', 't', 'y', 'yes')

KIMAI_API_URL = os.getenv("KIMAI_API_URL")
KIMAI_API_KEY = os.getenv("KIMAI_API_KEY")
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL")
CRON_SCHEDULE = os.getenv("CRON_SCHEDULE", "30 8 * * *")
SKIP_VERIFY_CERTIFICATE = get_env_bool("SKIP_VERIFY_CERTIFICATE", False)
TZ = ZoneInfo(os.getenv("TZ", "UTC"))
REQUIRED_ENV_VARS = {
    "KIMAI_API_URL": KIMAI_API_URL,
    "KIMAI_API_KEY": KIMAI_API_KEY,
    "DISCORD_WEBHOOK_URL": DISCORD_WEBHOOK_URL
}

missing = [k for k, v in REQUIRED_ENV_VARS.items() if not v]

if missing:
    raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")

# --- Cron Schedule Parser ---
try:
    CRON_TRIGGER = CronTrigger.from_crontab(CRON_SCHEDULE, timezone=TZ)
except ValueError as e:
    raise RuntimeError(f"Invalid CRON_SCHEDULE environment variable: {e}")

print(f"Cronjob scheduled with format: {CRON_SCHEDULE} (timezone: {TZ})")

# --- FastAPI & Scheduler ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.add_job(post_absences_to_discord, CRON_TRIGGER, id="daily_cronjob", misfire_grace_time=3600, replace_existing=True)
    scheduler.start()
    yield
    scheduler.shutdown()

scheduler = AsyncIOScheduler(timezone=TZ)
app = FastAPI(lifespan=lifespan)

# --- Metrics ---
METRIC_ABSENCES_POSTED = Gauge(
    'absences_posted_total', 
    'Total number of absences posted to Discord'
)

METRIC_ERRORS = Counter(
    'errors_total', 
    'Total number of errors encountered during execution'
)

# --- Retry Helper ---
async def retry_async(func, max_retries=3, description="operation"):
    for attempt in range(max_retries):
        try:
            return await func()
        except Exception as err:
            if attempt < max_retries - 1:
                wait = 2 ** (attempt + 1)
                print(f"{description} failed (attempt {attempt + 1}/{max_retries}): {type(err).__name__}: {err} — retrying in {wait}s")
                await asyncio.sleep(wait)
            else:
                raise

# --- Kimai Models ---
class User(BaseModel):
    apiToken: Optional[bool] = None
    locale: Optional[str] = None
    timezone: Optional[str] = None
    language: Optional[str] = None
    initials: Optional[str] = None
    color_safe: Optional[str] = None
    id: Optional[int] = None
    alias: Optional[str] = None
    title: Optional[str] = None
    avatar: Optional[str] = None
    username: str
    email: str
    accountNumber: Optional[str] = None
    enabled: Optional[bool] = None
    systemAccount: Optional[bool] = None
    color: Optional[str] = None

class Absence(BaseModel):
    id: Optional[int] = None
    user: User
    date: str
    duration: Optional[int] = None
    type: Optional[str] = None
    status: Optional[str] = None
    halfDay: Optional[bool] = None

# --- Kimai API Functions ---
async def get_absences(user: Optional[int] = None, begin: Optional[datetime] = None, end: Optional[datetime] = None) -> List[Absence]:
    headers = {
        "Authorization": f"Bearer {KIMAI_API_KEY}",
        "Content-Type": "application/json"
    }
    params = {}

    if begin:
        params["begin"] = begin.isoformat()

    if end:
        params["end"] = end.isoformat()

    if user is not None:
        params["user"] = user

    async def _fetch():
        async with httpx.AsyncClient(verify=not SKIP_VERIFY_CERTIFICATE, timeout=30) as client:
            response = await client.get(f"{KIMAI_API_URL}/absences", headers=headers, params=params)
            response.raise_for_status()
            absences_data = response.json()
            return [Absence(**absence) for absence in absences_data]

    return await retry_async(_fetch, description="Kimai get_absences")
    
async def get_users() -> List[User]:
    headers = {
        "Authorization": f"Bearer {KIMAI_API_KEY}",
        "Content-Type": "application/json"
    }

    async def _fetch():
        async with httpx.AsyncClient(verify=not SKIP_VERIFY_CERTIFICATE, timeout=30) as client:
            response = await client.get(f"{KIMAI_API_URL}/users", headers=headers)
            response.raise_for_status()
            users_data = response.json()
            return [User(**user) for user in users_data]

    return await retry_async(_fetch, description="Kimai get_users")
    
# --- Sync Functions ---
async def post_absences_to_discord():
    print(f"Job started at {datetime.now(TZ).isoformat()}")
    try:
        if DISCORD_WEBHOOK_URL:
            today = datetime.now(TZ).date()
            start_search = datetime(today.year, today.month, today.day, 1, 1)
            end_search = datetime(today.year, today.month, today.day, 23, 59, 59)
            absences = []
            users = await get_users()

            for user in users:
                user_absences = await get_absences(user.id, start_search, end_search)
                absences.extend(user_absences)
            
            table_header = "`{:<15} {:<15} {:<10}`".format("User", "Type", "Duration")
            table_rows = [table_header]

            for absence in absences:
                user = absence.user.alias if absence.user.alias else absence.user.username
                duration = "Full day"

                if absence.halfDay:
                    duration = "Half day"
                elif absence.duration is not None and absence.duration > 0:
                    hours = absence.duration / 3600
                        
                    if hours < 8:
                        duration = f"{hours:g}h"

                row = "`{:<15} {:<15} {:<10}`".format(
                    user,
                    absence.type.capitalize() if absence.type else "N/A",
                    duration
                )
                table_rows.append(row)

            embed = {
                "title": f"Absences for {today.strftime('%Y-%m-%d')}",
                "description": "\n".join(table_rows)
            }

            async def _post():
                async with httpx.AsyncClient(verify=not SKIP_VERIFY_CERTIFICATE, timeout=30) as client:
                    resp = await client.post(DISCORD_WEBHOOK_URL, json={"embeds": [embed]})
                    resp.raise_for_status()

            await retry_async(_post, description="Discord post")

            METRIC_ABSENCES_POSTED.set(len(absences))
    except Exception as e:
        print(f"Error posting absences to Discord: {type(e).__name__}: {e}")
        METRIC_ERRORS.inc()

# --- FastAPI Endpoints ---
@app.get("/healthz")
async def healthz_endpoint():
    return {"status": "running"}

@app.get("/metrics")
async def metrics_endpoint():
    return Response(content=generate_latest(), media_type=CONTENT_TYPE_LATEST)