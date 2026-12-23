================================================================
CAPTAIN RICK'S BANDWIDTH TESTER (BT) — by AARPOTECH
================================================================
Status, as the Captain designates it: PATENT PENDING
(his designation; no government filing is asserted here).

A program by itself. Our own code — Python standard library
only, no borrowed tester. It pings (TCP handshake round-trip,
honestly labeled an application-level ping, not ICMP), it
sends and receives, it monitors both, and it writes its own
data log (bt-log.jsonl, beside the program).

THE COOKIE TOSS — her flat-out benchmark:
400,000 cookie units out, 400,000 back, each direction timed.
How fast they go and how fast they come back IS the speed.
The toss runs between our own cookies only — BT's own echo
server on the same machine. Nothing is fired at any third
party.

TWO METERS, DISTINCT AND LABELED:
- LOAD METER (strain): green / yellow / red from latency and
  loss. Red means flat-out — the connection is straining.
- BENCHMARK METER (performance): scores a benchmark run by
  the count it brought home, on the scale the Captain set
  from the Cookie Toss bar (2026-12-23):
    GREEN  = 400,000 (the bar, the max)
    YELLOW = 200,000
    RED    = anything under 100,000
  The bands slope between the anchors. High is green here —
  the opposite reading from a load meter, and the two are
  never mixed.

RUN IT:
  python3 bt.py                      quick test (20 pings)
  python3 bt.py --pings 400          the 400-ping run
  python3 bt.py --cookie-toss 400000 the Cookie Toss
  python3 bt.py --flat-out 10        push the rate 10 seconds

Full readable source rides in this package (bt.py) — no black
boxes. Under the AARPOTECH license; AARPOTECH is licensor.
Access: buyers, administration, and the program itself.
================================================================
