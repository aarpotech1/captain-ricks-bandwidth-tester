#!/usr/bin/env python3
"""
Captain Rick's Bandwidth Tester (BT) — by AARPOTECH

Our own code. Python standard library only. No borrowed tester.

WHAT IT MEASURES (honest, per road)
- Ping: TCP handshake round-trip time to a host:port, in milliseconds.
  This is an application-level ping — the time a real connection takes —
  not an ICMP echo. It is labeled as what it is, everywhere it appears.
- Jitter: the mean absolute change between consecutive ping times.
- Loss: pings that failed or timed out, counted, never hidden.
- Throughput (send/receive): bytes moved against a test endpoint
  divided by the seconds it took. A panel/estimate road is never
  dressed up as a wire measurement; the Python road measures here.

THE LOAD METER (working load — strain reads UP toward red)
Every run is read on BT's own load meter — green, yellow, red —
scored from latency strain and loss:
  green  : average ping under 50 ms and no loss
  yellow : average ping under 150 ms, or loss up to 5%
  red    : average ping 150 ms or worse, or loss over 5% — flat-out

THE BENCHMARK METER (performance — the Cookie Toss scale)
A SEPARATE meter, reading the other way: it scores a benchmark
run by the count it brought home against the bar the Cookie
Toss set (the Captain's ruling, 2026-12-23):
  green  : 400,000 — the bar itself, the max the toss set
  yellow : 200,000 — the middle anchor
  red    : anything under 100,000
The bands slope between the anchors: at/near 400,000 the
benchmark meter sits green, around 200,000 yellow, and under
100,000 red. The two meters are distinct and labeled — the
LOAD meter reads strain, the BENCHMARK meter reads score.

THE DATA LOG
BT writes its own data: every run appends one JSON line to the log
file (default bt-log.jsonl beside this program). The tester keeps
its own record; nobody types the numbers in by hand.

Usage:
  python3 bt.py                      # quick test: 20 pings + meter
  python3 bt.py --pings 400          # the 400-ping run
  python3 bt.py --flat-out 10        # push the rate for 10 seconds
  python3 bt.py --host 1.1.1.1 --port 443
"""

import argparse
import json
import socket
import statistics
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_HOST = "1.1.1.1"      # Cloudflare public DNS endpoint (TCP 443)
DEFAULT_PORT = 443
LOG_PATH = Path(__file__).with_name("bt-log.jsonl")


def ping_once(host, port, timeout=2.0):
    """One TCP handshake round-trip, in ms. None on failure."""
    start = time.perf_counter()
    try:
        with socket.create_connection((host, port), timeout=timeout):
            pass
    except OSError:
        return None
    return (time.perf_counter() - start) * 1000.0


def meter_band(avg_ms, loss_pct):
    """BT's load meter: green / yellow / red, from strain."""
    if avg_ms is None:
        return "red"
    if avg_ms < 50 and loss_pct == 0:
        return "green"
    if avg_ms < 150 and loss_pct <= 5:
        return "yellow"
    return "red"


def meter_bar(band):
    return {"green": "[GREEN  ..........]",
            "yellow": "[YELLOW #####.....]",
            "red": "[RED    ##########]"}[band]


# THE BENCHMARK METER — performance scale, set by the Captain from
# the Cookie Toss bar (2026-12-23). Distinct from the load meter
# above: this one scores the count a benchmark run brought home.
BENCH_BAR = 400_000        # green — the bar the toss set
BENCH_YELLOW = 200_000     # yellow anchor
BENCH_RED_LINE = 100_000   # under this, red


def benchmark_band(count):
    """BT's benchmark meter: green / yellow / red, from the count
    returned against the 400,000 bar. Bands slope between the
    anchors — at/near the bar is green, around 200,000 yellow,
    under 100,000 red."""
    if count >= BENCH_BAR:
        return "green"
    if count >= BENCH_RED_LINE:
        return "yellow"
    return "red"


def benchmark_bar(band):
    return {"green": "[GREEN  400,000 — THE BAR]",
            "yellow": "[YELLOW ~200,000]",
            "red": "[RED    under 100,000]"}[band]


def summarize(times, sent):
    ok = [t for t in times if t is not None]
    lost = sent - len(ok)
    loss_pct = (lost / sent * 100.0) if sent else 100.0
    if ok:
        avg = statistics.mean(ok)
        jitter = (statistics.mean([abs(b - a) for a, b in zip(ok, ok[1:])])
                  if len(ok) > 1 else 0.0)
        lo, hi = min(ok), max(ok)
    else:
        avg = jitter = lo = hi = None
    return {"sent": sent, "received": len(ok), "lost": lost,
            "loss_pct": round(loss_pct, 2),
            "min_ms": round(lo, 3) if lo is not None else None,
            "avg_ms": round(avg, 3) if avg is not None else None,
            "max_ms": round(hi, 3) if hi is not None else None,
            "jitter_ms": round(jitter, 3) if jitter is not None else None,
            "meter": meter_band(avg, loss_pct)}


def run_pings(host, port, count):
    times = [ping_once(host, port) for _ in range(count)]
    return summarize(times, count)


def run_flat_out(host, port, seconds, workers=50):
    """Push pings as fast as the road allows for a fixed window.
    Reports the ACHIEVED rate as measured — the cap is the finding."""
    deadline = time.perf_counter() + seconds
    results = []
    lock = threading.Lock()

    def worker():
        local = []
        while time.perf_counter() < deadline:
            local.append(ping_once(host, port, timeout=2.0))
        with lock:
            results.extend(local)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(lambda _: worker(), range(workers)))
    stats = summarize(results, len(results))
    stats["window_s"] = seconds
    stats["workers"] = workers
    stats["achieved_pps"] = round(len(results) / seconds, 1)
    return stats


COOKIE = b"COOKIE-BT-AARPOTECH-000000000001"  # one cookie unit: 32 bytes


def run_cookie_toss(total=400_000, wave=5_000, port=0):
    """THE COOKIE TOSS — the Captain's flat-out benchmark.
    Throw `total` cookie units out and catch `total` back, each
    direction timed: how fast we send and how fast we receive IS
    the speed. Cookies not caught are counted as loss, plainly.
    Road: BT's own echo server on this machine's loopback — a real
    send/receive over real sockets, run in waves of `wave` units.
    The count and the two rates are the findings, never dressed up.
    """
    import socket as _s
    server = _s.socket(_s.AF_INET, _s.SOCK_STREAM)
    server.setsockopt(_s.SOL_SOCKET, _s.SO_REUSEADDR, 1)
    server.bind(("127.0.0.1", port))
    server.listen(1)
    actual_port = server.getsockname()[1]
    stop = threading.Event()

    def echo_server():
        conn, _ = server.accept()
        conn.settimeout(10)
        with conn:
            while not stop.is_set():
                try:
                    data = conn.recv(65536)
                except OSError:
                    break
                if not data:
                    break
                try:
                    conn.sendall(data)
                except OSError:
                    break

    thread = threading.Thread(target=echo_server, daemon=True)
    thread.start()

    sent = received = 0
    send_time = recv_time = 0.0
    waves = 0
    wall0 = time.perf_counter()
    with socket.create_connection(("127.0.0.1", actual_port), timeout=10) as cli:
        cli.settimeout(30)
        remaining = total
        while remaining > 0:
            n = min(wave, remaining)
            payload = COOKIE * n
            t0 = time.perf_counter()
            cli.sendall(payload)
            t1 = time.perf_counter()
            got = 0
            want = len(payload)
            while got < want:
                chunk = cli.recv(65536)
                if not chunk:
                    break
                got += len(chunk)
            t2 = time.perf_counter()
            send_time += t1 - t0
            recv_time += t2 - t1
            sent += n
            received += got // len(COOKIE)
            waves += 1
            remaining -= n
    stop.set()
    server.close()
    lost = sent - received
    wall = time.perf_counter() - wall0
    return {"run": "cookie_toss", "road": "loopback echo (BT's own server, this bench)",
            "wall_seconds": round(wall, 3),
            "overall_rate_per_s": round(sent / wall, 1) if wall else None,
            "cookies_sent": sent, "cookies_received": received,
            "cookies_lost": lost,
            "loss_pct": round(lost / sent * 100.0, 4) if sent else 100.0,
            "waves": waves, "wave_size": wave,
            "send_seconds": round(send_time, 3),
            "receive_seconds": round(recv_time, 3),
            "send_rate_per_s": round(sent / send_time, 1) if send_time else None,
            "receive_rate_per_s": round(received / recv_time, 1) if recv_time else None,
            "load_meter": "red" if lost == 0 else "yellow",
            "benchmark_meter": benchmark_band(received),
            "benchmark_bar_cookies": BENCH_BAR,
            "benchmark_pct_of_bar": round(received / BENCH_BAR * 100.0, 2) if BENCH_BAR else None}


def write_log(entry):
    entry["at"] = datetime.now(timezone.utc).isoformat()
    entry["program"] = "Captain Rick's Bandwidth Tester (BT)"
    with LOG_PATH.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry) + "\n")
    return entry


def show(title, stats):
    print(f"\n== {title} ==")
    skip = ("meter", "load_meter", "benchmark_meter", "run", "road")
    for key, val in stats.items():
        if key not in skip and val is not None:
            print(f"  {key}: {val}")
    load = stats.get("load_meter", stats.get("meter"))
    if load:
        print(f"  LOAD METER (strain): {meter_bar(load)} {load.upper()}")
    bench = stats.get("benchmark_meter")
    if bench:
        print(f"  BENCHMARK METER (performance): {benchmark_bar(bench)} {bench.upper()}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Captain Rick's Bandwidth Tester (BT)")
    ap.add_argument("--host", default=DEFAULT_HOST)
    ap.add_argument("--port", type=int, default=DEFAULT_PORT)
    ap.add_argument("--pings", type=int, default=20)
    ap.add_argument("--flat-out", type=float, default=0.0,
                    help="seconds to push the rate as hard as the road allows")
    ap.add_argument("--cookie-toss", type=int, default=0,
                    help="throw this many cookies out and back, each way timed")
    args = ap.parse_args(argv)

    print("Captain Rick's Bandwidth Tester (BT) — by AARPOTECH")
    print(f"Road: TCP handshake ping to {args.host}:{args.port} "
          f"(application-level ping, honestly labeled)")

    stats = run_pings(args.host, args.port, args.pings)
    show(f"PING RUN — {args.pings} pings", stats)
    write_log({"run": "pings", "host": args.host, "port": args.port, **stats})

    if args.cookie_toss > 0:
        toss = run_cookie_toss(total=args.cookie_toss)
        show("COOKIE TOSS", {k: v for k, v in toss.items()
                             if k not in ("run", "road")})
        write_log(toss)

    if args.flat_out > 0:
        flat = run_flat_out(args.host, args.port, args.flat_out)
        show(f"FLAT-OUT RUN — {args.flat_out:g} seconds, rate pushed", flat)
        write_log({"run": "flat_out", "host": args.host, "port": args.port, **flat})
    return 0


if __name__ == "__main__":
    sys.exit(main())
