# Dock Turnaround Analytics Dashboard

Flask dashboard prototype that tracks truck turnaround at a loading dock: live video with an event timeline, role-specific views, a SQLite event store and CSV and PDF export.

## Important: how events are produced

This version **does not run an object detector**. It plays a recorded dock video and emits events from a predefined, frame-indexed timeline, which are overlaid on the video, stored in the database and pushed to the browser. It demonstrates the product workflow and data model. Replacing the timeline with real detections is the next step.

## Features

- MJPEG video feed with event overlay
- Real-time updates over Socket.IO
- Operations, supervisor, executive and admin views
- SQLite models for configuration, users, trucks and events (SQLAlchemy)
- CSV and PDF report export
- Migration script from earlier JSON files

## Setup

```bash
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`. Place your own video at `static/dockk.mp4` (not included). The timeline's frame numbers match the original recording.

## Files

| File | Purpose |
|---|---|
| `app.py` | Routes, video streaming, event timeline, exports |
| `database.py` | Models and data access |
| `migrate_to_db.py`, `verify_database.py` | JSON to SQLite migration and checks |
| `database_examples.py` | Usage examples |

## Security note

Login credentials and the session secret in this repository are **demo values** hardcoded for local use. Replace them with proper authentication and environment-based secrets before any deployment.
