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

----------------------------------------------------------------
FINE PRINT
----------------------------------------------------------------
        ******************************************
        *      AARPOTECH · SEAL OF INTEGRITY      *
        ******************************************
        True words in the papers. Honest counts
        on the bench. Nothing forced on anybody.

Everything we sell is a program that we package.

FCC NOTICE — RECEIVE-ONLY SOFTWARE. This program is software only. It contains no radio transmitter and no radio receiver, it emits no radio-frequency energy, and it is not a radio frequency device under 47 CFR 2.801 or 47 CFR Part 15; no FCC equipment authorization is required for this software, none is held for it, and AARPOTECH claims no FCC certification, approval, or endorsement for it. The program reads data published for the public (such as USGS and NASA feeds) and plays, by link, the streams that licensed stations publish for the public, over your own device's internet connection; the stations — not this program — hold the FCC licenses for their transmissions. Any radio hardware you use with this program (your telephone, or a receiver or antenna you supply) is the equipment of its own manufacturer, which is responsible for that hardware's compliance with Part 15 of the FCC Rules; the maker of this software is not the manufacturer of your hardware. Operation of any radio frequency device is subject to the condition that it must not cause harmful interference (47 CFR 15.5). This software is not designed or marketed to receive cellular telephone frequencies, and it must not be used to intercept private communications (47 CFR 15.9 and 15.121; 18 U.S.C. 2511; 47 U.S.C. 605).


THE CAPTAIN'S COMPILED NOTES
----------------------------
The Captain's own notes for this build — compiled and edited
from the note papers in this folder — stand in COMPILED-NOTES.txt,
distributed with her papers under the house Notes Law
(December 23, 2026).

=====================================================================
TESTERS WANTED — CAPTAIN RICK'S BANDWIDTH TESTER
=====================================================================
The Captain is asking for testers, and for design help, to bring
her up to par.

What to test: the meter against your own connection; the dial, lights, and sound at each color; and the log she keeps.

How to report: open an Issue on her GitHub repo and say what you
pressed, what happened, and your device and browser. Design help
is welcome by the same road.

THE CAPTAIN'S PROMISE: testers and design helpers whose work lands
in the build will be mentioned in the final build for their
attributes — your name in her credits, for what you gave.

