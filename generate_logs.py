#!/usr/bin/env python3
"""Generate a realistic web app log file with mixed log levels for testing."""

import argparse
import random
import time
from datetime import datetime

# --- value generators ---

USERNAMES = ["alice", "bob", "carol", "dave", "eve", "frank", "grace", "henry"]
ENDPOINTS  = ["/api/users", "/api/orders", "/api/products", "/api/payments",
              "/api/auth/login", "/api/inventory", "/api/reports", "/api/search"]
DB_TABLES  = ["users", "orders", "products", "sessions", "payments", "audit_log"]
SERVICES   = ["payment-gateway", "email-service", "auth-provider", "cdn", "analytics-api"]
HTTP_ERRS  = [400, 401, 403, 404, 422, 500, 502, 503, 504]


def ip():
    return f"{random.randint(1,223)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}"

def uid():
    return random.randint(1000, 99999)

def oid():
    return f"ord_{random.randint(100000, 999999)}"

def sid():
    chars = "abcdef0123456789"
    return "".join(random.choices(chars, k=12))

def ms(lo, hi):
    return random.randint(lo, hi)

def mb(lo, hi):
    return random.randint(lo, hi)

def pct(lo, hi):
    return random.randint(lo, hi)

def user():
    return random.choice(USERNAMES)

def endpoint():
    return random.choice(ENDPOINTS)

def table():
    return random.choice(DB_TABLES)

def service():
    return random.choice(SERVICES)


# --- message callables ---
# Each entry is a zero-argument callable returning a fully-formed log message.

MESSAGES = {
    "INFO": [
        lambda: f"GET {endpoint()}/{uid()} 200 {ms(5,150)}ms - {ip()}",
        lambda: f"POST /api/auth/login 200 {ms(20,80)}ms - user={user()} ip={ip()}",
        lambda: f"PUT {endpoint()}/{uid()} 204 {ms(10,120)}ms - {ip()}",
        lambda: f"DELETE /api/sessions/{sid()} 200 {ms(5,40)}ms - {ip()}",
        lambda: f"POST /api/orders 201 {ms(30,200)}ms - {oid()} ip={ip()}",
        lambda: f"GET /api/products?page={random.randint(1,20)}&limit=25 200 {ms(10,90)}ms",
        lambda: f"DB query OK: SELECT FROM {table()} WHERE id={uid()} ({ms(1,18)}ms)",
        lambda: f"DB query OK: SELECT FROM {table()} ({ms(2,30)}ms, {random.randint(1,500)} rows)",
        lambda: f"DB transaction committed: {oid()} ({ms(5,40)}ms)",
        lambda: f"DB connection acquired from pool in {ms(1,8)}ms ({random.randint(1,15)}/20 active)",
        lambda: f"User {user()} authenticated via JWT, user_id={uid()}",
        lambda: f"Session created for user_id={uid()}, expires in 3600s (token={sid()})",
        lambda: f"User {user()} logged out, session {sid()} invalidated",
        lambda: f"OAuth token refreshed for user_id={uid()}",
        lambda: f"Password reset email sent to {user()}@example.com",
        lambda: f"Cache hit: {endpoint()}/{uid()} (TTL {random.randint(10,300)}s remaining)",
        lambda: f"Cache miss: {endpoint()}/{uid()}, fetching from DB",
        lambda: f"Background job completed: cleanup_expired_sessions, removed {random.randint(1,80)} records",
        lambda: f"Health check passed: db={ms(1,10)}ms cache={ms(1,5)}ms queue=ok",
        lambda: f"Server startup complete on port 8080 (env=production, workers={random.randint(2,8)})",
    ],
    "WARNING": [
        lambda: f"Heap usage at {pct(75,89)}% ({mb(3000,4400)}MB / 5120MB) — GC pressure increasing",
        lambda: f"GC pause: {ms(200,800)}ms, freed {mb(100,600)}MB — consider tuning heap",
        lambda: f"Swap usage at {pct(40,70)}%, system under memory pressure",
        lambda: f"Slow DB query: SELECT FROM {table()} ({ms(500,2900)}ms) — missing index?",
        lambda: f"DB connection pool near capacity: {random.randint(16,19)}/20 connections in use",
        lambda: f"DB replication lag: {ms(800,4000)}ms on replica — read queries may return stale data",
        lambda: f"Failed login attempt for user={user()} from {ip()} (attempt {random.randint(2,4)}/5)",
        lambda: f"JWT token expiring soon for user_id={uid()} (expires in {random.randint(60,300)}s)",
        lambda: f"Suspicious activity: {random.randint(5,20)} failed auth attempts from {ip()} in 60s",
        lambda: f"Rate limit warning: user_id={uid()} at {random.randint(80,95)}/100 req/min",
        lambda: f"Upstream {service()} latency degraded: avg {ms(400,1500)}ms (threshold: 300ms)",
        lambda: f"Retry attempt {random.randint(1,2)}/3 — {service()} returned 503",
        lambda: f"GET {endpoint()}?export=true took {ms(3000,8000)}ms — query needs optimisation",
        lambda: f"Disk usage at {pct(78,89)}% on /var/data — consider cleanup",
        lambda: f"Deprecated endpoint GET /api/v1/users called by {ip()} — use /api/v2/users",
    ],
    "ERROR": [
        lambda: f"DB connection failed: timeout after {ms(5,30)}s — pool exhausted",
        lambda: f"DB query failed: deadlock detected on {table()} (txn rolled back)",
        lambda: f"DB replica unreachable: connection refused on replica-02:5432",
        lambda: f"POST /api/payments 500 {ms(2000,8000)}ms — {service()} timeout, {oid()} rolled back",
        lambda: f"GET {endpoint()}/{uid()} 502 {ms(5000,15000)}ms — upstream {service()} unreachable",
        lambda: f"POST /api/auth/login 401 {ms(20,60)}ms — account locked after 5 failed attempts: user={user()}",
        lambda: f"JWT verification failed for user_id={uid()}: signature invalid (possible token tampering)",
        lambda: f"OAuth callback error: state mismatch — possible CSRF attempt from {ip()}",
        lambda: f"Heap usage critical: {pct(95,99)}% ({mb(4800,5100)}MB / 5120MB) — OOM risk",
        lambda: f"OOM killer invoked: process worker-{random.randint(1,8)} (pid {random.randint(10000,30000)}) terminated",
        lambda: f"Unhandled exception in POST /api/orders: NullPointerException at OrderService.java:142",
        lambda: f"HTTP {random.choice(HTTP_ERRS)}: {endpoint()}/{uid()} — {service()} returned invalid response",
        lambda: f"Failed to write audit log: disk full on /var/log (inode exhaustion)",
        lambda: f"Max retries exceeded for {service()} — circuit breaker OPEN",
        lambda: f"Data integrity error: checksum mismatch on payment record {oid()}",
    ],
}

WEIGHTS = {"INFO": 0.60, "WARNING": 0.25, "ERROR": 0.15}


def make_entry():
    levels  = list(WEIGHTS.keys())
    weights = list(WEIGHTS.values())
    level   = random.choices(levels, weights=weights, k=1)[0]
    message = random.choice(MESSAGES[level])()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return f"{timestamp} [{level}] {message}"


def main():
    parser = argparse.ArgumentParser(description="Generate a realistic app.log file.")
    parser.add_argument("output", nargs="?", default="app.log", help="Output file path (default: app.log)")
    parser.add_argument("-n", "--lines", type=int, default=200, help="Number of log lines to generate (default: 200)")
    parser.add_argument("-d", "--delay", type=float, default=0.5, help="Seconds between lines (default: 0.5)")
    args = parser.parse_args()

    print(f"Writing {args.lines} lines to {args.output!r} (delay: {args.delay}s) — Ctrl+C to stop early.")
    with open(args.output, "w") as f:
        for i in range(1, args.lines + 1):
            entry = make_entry()
            f.write(entry + "\n")
            f.flush()
            print(f"[{i:>3}/{args.lines}] {entry}")
            if i < args.lines:
                time.sleep(args.delay)


if __name__ == "__main__":
    main()
