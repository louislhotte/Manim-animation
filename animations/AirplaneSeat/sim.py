"""The lost boarding pass, simulated two ways and solved exactly.

Passengers board one by one, ``0 .. n-1`` (``n - 1`` is you). Passenger ``i`` owns
seat ``i``. Passenger 0 has lost the boarding pass and sits in a seat chosen at
random. Every later passenger takes their own seat if it is free, and a free seat
chosen at random if it is not.

* ``board(n, rng)`` plays one flight seat by seat (what the plane shows), and asserts
  the two facts the film's argument rests on, as they happen: whenever someone is
  bumped, the free seats are exactly passenger 0's seat and the seats of everyone
  still to board; and when you board, the one free seat is passenger 0's or yours.
* ``chains(n, flights, rng)`` plays many flights at once using only those facts: a
  bumped passenger ``k`` picks among ``{0} U {k+1 .. n-1}``. Vectorised: a million
  flights of 300 take a second.
* ``exact(n)`` is the probability, as a ``Fraction``, from the recursion
  ``f(n) = (1 + f(2) + ... + f(n-1)) / n``: the first pick ends the story (own
  seat: you win; yours: you lose) or hands it to the owner of seat ``s``, who faces
  the same problem with ``n - s`` seats.
* ``p_bumped(n, k) = 1 / (n - k + 1)``: the chance that passenger ``k`` (``k >= 1``)
  finds their seat taken. Their sum is ``H(n) - 1``.

Seats here are *logical* (seat ``i`` belongs to passenger ``i``); ``kit.Plane`` maps
them onto the 300 physical seats of the drawing.
"""

from __future__ import annotations

from fractions import Fraction

import numpy as np

N = 300


class FreeSeats:
    """The free seats: O(1) random pick, O(1) removal (swap with the last)."""

    def __init__(self, n):
        self.seats = list(range(n))
        self.where = list(range(n))

    def __len__(self):
        return len(self.seats)

    def __contains__(self, s):
        return self.where[s] >= 0

    def take(self, s):
        i = self.where[s]
        last = self.seats[-1]
        self.seats[i] = last
        self.where[last] = i
        self.seats.pop()
        self.where[s] = -1

    def pick(self, rng):
        return self.seats[int(rng.integers(len(self.seats)))]


def board(n, rng):
    """One flight, seat by seat.

    Returns ``{"seat": seat taken by each passenger, "bumped": [(passenger, free
    seats when they chose, seat they took)], "first": seat passenger 0 took,
    "won": you sat in your own seat}``. Passenger 0's own choice is ``bumped``'s
    first row (they choose among all ``n`` seats)."""
    free = FreeSeats(n)
    seat = [-1] * n
    chosen = []
    for p in range(n):
        if p == 0 or p not in free:
            if p > 0:  # the facts the argument stands on
                assert set(free.seats) == {0, *range(p + 1, n)}, (p, sorted(free.seats))
            if p == n - 1:
                assert len(free) == 1 and free.seats[0] == 0
            s = free.pick(rng)
            chosen.append((p, len(free), s))
        else:
            s = p
        free.take(s)
        seat[p] = s
    assert len(free) == 0
    return {"seat": seat, "bumped": chosen, "first": seat[0], "won": seat[n - 1] == n - 1}


def chains(n, flights, rng, record=False):
    """``flights`` flights at once. Returns ``won`` (bool per flight) and the number
    of times each passenger was bumped (``bumps[k]``, k >= 1), and, with ``record``,
    each flight's number of bumped passengers."""
    k = np.zeros(flights, dtype=np.int64)  # who is choosing now (0 = the first passenger)
    alive = np.ones(flights, dtype=bool)
    won = np.zeros(flights, dtype=bool)
    bumps = np.zeros(n, dtype=np.int64)
    per_flight = np.zeros(flights, dtype=np.int64)
    while alive.any():
        idx = np.flatnonzero(alive)
        kk = k[idx]
        m = n - kk  # free seats: {0} U {k+1 .. n-1}
        u = np.floor(rng.random(idx.size) * m).astype(np.int64)
        s = np.where(u == 0, 0, kk + u)
        home = s == 0
        won[idx[home]] = True
        hit = ~home  # seat s's owner is bumped (s = n-1: you)
        np.add.at(bumps, s[hit], 1)
        per_flight[idx[hit]] += 1
        stop = home | (s == n - 1)
        alive[idx[stop]] = False
        k[idx[~stop]] = s[~stop]
    return (won, bumps, per_flight) if record else (won, bumps)


def exact(n):
    """P(your seat is free) with ``n`` seats, as a ``Fraction``."""
    if n == 1:
        return Fraction(1)
    f = {2: Fraction(1, 2)}
    total = Fraction(0)  # f(2) + ... + f(m-1)
    for m in range(3, n + 1):
        total += f[m - 1]
        f[m] = (1 + total) / m
    return f[n]


def p_bumped(n, k):
    """The chance that passenger ``k`` (0-based, k >= 1) finds their seat taken."""
    return Fraction(1, n - k + 1)


def harmonic(n):
    return sum(Fraction(1, i) for i in range(1, n + 1))
