# SentinelLog

A lightweight, developer-first log ingestion pipeline that turns raw system logs into structured events — ready for normalization, rule evaluation, and long-term analysis.

> **Status:** Early stage (Part 1) — collector + API + database foundation running in Docker, with migrations and first ingestion flow validated.

<br />

## 🎥 Project Video (Part 1)

[![SentinelLog — Part 1](https://img.youtube.com/vi/LKJ87b-vFk0/0.jpg)](https://youtu.be/LKJ87b-vFk0)

- **Part 1:** CLI collector (Typer/Click) → FastAPI → PostgreSQL (Docker) + Alembic migrations  
- **Next:** Event schema (Pydantic), batch ingestion, auth/nginx parsers + tests, normalization & event typing

<br />

## Why SentinelLog?

Most raw logs are noisy, inconsistent, and hard to query. SentinelLog focuses on creating a clean, scalable ingestion path:

- **Collect** logs from multiple sources (system + app)
- **Parse** and enrich them into structured records
- **Normalize** into a common event schema
- **Classify** by `event_type` to support rules and future detections

<br />

## Core Components

### Backend (FastAPI + PostgreSQL + Alembic)
The backend exposes endpoints to ingest events and persists them in PostgreSQL with schema versioning via Alembic.

**Models (current):**
- **`Logs`**: main storage for accepted events, where rules/conditions will be applied.
- **`LogsError`**: storage for entries that need cleanup/normalization or failed validation.

This separation keeps the main dataset clean while still preserving the original signal for later processing.

### Collector (CLI with Typer/Click)
A CLI designed to collect, enrich, and send log events to the API.

**Current focus:**
- Send collected logs to the API reliably

**Planned upgrades:**
- Configurable `USER_URL`
- Status/health verification before sending
- Continuous collection mode (run until stopped)
- Batch ingestion from real log files (`auth.log`, `nginx access.log`)

### Docker Compose
Everything is containerized for a reproducible environment:
- PostgreSQL
- FastAPI backend
- Collector

<br />

## Roadmap

### ✅ Part 1 — Foundation
- CLI experiments with requests + Typer/Click
- FastAPI test endpoints to validate ingestion flow
- PostgreSQL integration with Docker Compose
- Alembic migrations + schema versioning
- Initial data models (`Logs`, `LogsError`)

### 🔜 Part 2 — Parsing & Event Schema
- Define an **event schema** using **Pydantic** (base + common fields)
- Consolidate CLI to read real files and send **batch events**
- Implement parsers for:
  - `auth.log` (Linux auth)
  - `nginx access.log`
- Add **unit tests** for parsing and edge cases
- Begin normalization + map records into **`event_type`**

<br />

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy, Alembic  
- **Database:** PostgreSQL  
- **Collector:** Python, Typer/Click, requests  
- **Infra:** Docker, Docker Compose  
- **Testing (planned):** Pytest

---
