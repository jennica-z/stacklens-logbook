# StackLens Logbook

StackLens Logbook is a lightweight personal documentation space built for collecting debugging notes, project logs, technical references and long-term development records.

Content is stored as plain markdown files with Git-backed history tracking so notes remain portable and easy to maintain.

## Features

- Markdown editing
- Search support
- Page history tracking
- File attachments
- Dark mode
- Lightweight Git-based storage
- Docker-friendly deployment

## Quick Start

Build:

docker build -t stacklens-logbook .

Run:

docker run -p 8080:8080 stacklens-logbook

Open:

http://localhost:8080

## Project Structure

Dockerfile
repo/

StackLens Logbook is intended as a small personal archive for technical work rather than a large collaborative wiki platform.