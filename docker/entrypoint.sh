#!/bin/sh
set -e

echo "[Init] StackLens bootstrap..."

mkdir -p /data/repo
cd /data/repo

# 初始化 git repo（必须）
if [ ! -d ".git" ]; then
    echo "[Init] init git repo"

    git init
    git config user.email "stacklens@docker.local"
    git config user.name "stacklens"

    echo "# StackLens Logbook" > README.md
    echo "Init at $(date)" >> README.md

    git add .
    git commit -m "initial commit"
fi

# 防止空 HEAD
if ! git rev-parse HEAD >/dev/null 2>&1; then
    git add .
    git commit -m "fix empty repo"
fi

echo "[Init] repo ready"
export SECRET_KEY=${SECRET_KEY:-stacklens-default-secret-key-2026}

exec python -c "from stacklens.server import create_app; app = create_app(); app.run(host='0.0.0.0', port=8080)"