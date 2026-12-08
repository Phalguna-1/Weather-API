#!/bin/sh
set -e

cleanup() {
    echo "Shutting down..."
    if [ -n "${UVICORN_PID:-}" ]; then
        kill -TERM "$UVICORN_PID" 2>/dev/null || true
        wait "$UVICORN_PID" 2>/dev/null || true
    fi
    redis-cli shutdown 2>/dev/null || true
}

trap cleanup TERM INT

redis-server --daemonize yes --bind 127.0.0.1 --port 6379

attempts=0
until redis-cli ping >/dev/null 2>&1; do
    attempts=$((attempts + 1))
    if [ "$attempts" -ge 30 ]; then
        echo "Redis failed to start in time" >&2
        exit 1
    fi
    sleep 0.2
done

uvicorn main:app --host "${HOST:-0.0.0.0}" --port "${PORT:-8000}" &
UVICORN_PID=$!
wait "$UVICORN_PID"
