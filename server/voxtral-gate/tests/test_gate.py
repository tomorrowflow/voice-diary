"""Tests for `gate.EngineGate` — the sleep/wake decision logic.

Run inside the gate container so deps match prod. From `server/`, use the
Voxtral gate command in DEVELOPMENT.md §7.4.

The engine is an `httpx.MockTransport`, so no live vLLM is needed. What's
under test is *when* the gate decides to sleep or wake, not the proxying
itself — the proxy path is a thin relay verified end-to-end against the
real engine (see README).
"""

from __future__ import annotations

import asyncio

import httpx
import pytest

import gate as gate_mod
from gate import EngineGate


# --- helpers --------------------------------------------------------------


class FakeEngine:
    """Records the sleep/wake calls the gate makes."""

    def __init__(self, *, sleeping: bool = False, supports_sleep: bool = True) -> None:
        self.sleeping = sleeping
        self.supports_sleep = supports_sleep
        self.calls: list[str] = []

    def handler(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path
        self.calls.append(path)

        if not self.supports_sleep and path in ("/sleep", "/wake_up", "/is_sleeping"):
            return httpx.Response(404)

        if path == "/is_sleeping":
            return httpx.Response(200, json={"is_sleeping": self.sleeping})
        if path == "/sleep":
            self.sleeping = True
            return httpx.Response(200)
        if path == "/wake_up":
            self.sleeping = False
            return httpx.Response(200)
        return httpx.Response(200, content=b"ok")


def _gate(engine: FakeEngine) -> EngineGate:
    client = httpx.AsyncClient(transport=httpx.MockTransport(engine.handler))
    return EngineGate(client)


# --- bootstrap ------------------------------------------------------------


async def test_bootstrap_sleeps_engine_on_start(monkeypatch: pytest.MonkeyPatch) -> None:
    """A freshly-composed stack shouldn't sit on 20 GB until the first
    idle window elapses."""
    monkeypatch.setattr(gate_mod, "SLEEP_ON_START", True)
    engine = FakeEngine(sleeping=False)
    g = _gate(engine)

    await g.bootstrap()

    assert engine.sleeping is True
    assert g.status()["asleep"] is True
    assert g.status()["sleep_supported"] is True


async def test_bootstrap_degrades_to_passthrough_without_dev_mode() -> None:
    """No /is_sleeping route means the engine wasn't started with
    VLLM_SERVER_DEV_MODE=1. The gate must still proxy, just without
    reclaiming VRAM."""
    engine = FakeEngine(supports_sleep=False)
    g = _gate(engine)

    await g.bootstrap()

    assert g.status()["sleep_supported"] is False
    assert g.status()["asleep"] is False
    # Must not have attempted a sleep it can't perform.
    assert "/sleep" not in engine.calls


async def test_bootstrap_takes_control_of_an_engine_that_boots_after_the_timeout(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A boot slower than BOOT_TIMEOUT must release held requests but not
    switch sleep control off for good, or the 20 GB is held forever."""
    monkeypatch.setattr(gate_mod, "SLEEP_ON_START", True)
    monkeypatch.setattr(gate_mod, "BOOT_TIMEOUT", 0.05)
    monkeypatch.setattr(gate_mod, "BOOT_POLL_SECONDS", 0.0)
    engine = FakeEngine(sleeping=False)
    reachable = False

    def handler(request: httpx.Request) -> httpx.Response:
        if not reachable:
            raise httpx.ConnectError("engine booting", request=request)
        return engine.handler(request)

    g = EngineGate(httpx.AsyncClient(transport=httpx.MockTransport(handler)))
    booter = asyncio.create_task(g.bootstrap())
    await asyncio.wait_for(g._booted.wait(), timeout=1.0)

    await g.ensure_awake()  # passes through instead of hanging
    assert g.status()["sleep_supported"] is None

    reachable = True
    await asyncio.wait_for(booter, timeout=1.0)

    assert g.status()["sleep_supported"] is True
    assert engine.sleeping is True


# --- wake -----------------------------------------------------------------


async def test_ensure_awake_wakes_a_sleeping_engine(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(gate_mod, "SLEEP_ON_START", False)
    engine = FakeEngine(sleeping=True)
    g = _gate(engine)
    await g.bootstrap()

    await g.ensure_awake()

    assert engine.sleeping is False
    assert engine.calls.count("/wake_up") == 1


async def test_ensure_awake_is_a_noop_when_already_awake(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(gate_mod, "SLEEP_ON_START", False)
    engine = FakeEngine(sleeping=False)
    g = _gate(engine)
    await g.bootstrap()

    await g.ensure_awake()

    assert "/wake_up" not in engine.calls


async def test_concurrent_requests_wake_the_engine_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A burst of synthesis calls after an idle period must not fire N
    parallel /wake_up RPCs at the engine."""
    monkeypatch.setattr(gate_mod, "SLEEP_ON_START", False)
    engine = FakeEngine(sleeping=True)
    g = _gate(engine)
    await g.bootstrap()

    await asyncio.gather(*(g.ensure_awake() for _ in range(8)))

    assert engine.calls.count("/wake_up") == 1


# --- idle sleep -----------------------------------------------------------


async def test_maybe_sleep_waits_for_the_idle_window(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(gate_mod, "SLEEP_ON_START", False)
    monkeypatch.setattr(gate_mod, "IDLE_SECONDS", 300.0)
    engine = FakeEngine(sleeping=False)
    g = _gate(engine)
    await g.bootstrap()

    await g.maybe_sleep()

    assert engine.sleeping is False
    assert "/sleep" not in engine.calls


async def test_maybe_sleep_sleeps_once_past_the_idle_window(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(gate_mod, "SLEEP_ON_START", False)
    monkeypatch.setattr(gate_mod, "IDLE_SECONDS", 0.0)
    engine = FakeEngine(sleeping=False)
    g = _gate(engine)
    await g.bootstrap()

    await g.maybe_sleep()

    assert engine.sleeping is True


async def test_maybe_sleep_never_sleeps_under_an_inflight_request(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The regression this guards: a synthesis longer than the idle window
    must not have the weights yanked out from under it."""
    monkeypatch.setattr(gate_mod, "SLEEP_ON_START", False)
    monkeypatch.setattr(gate_mod, "IDLE_SECONDS", 0.0)
    engine = FakeEngine(sleeping=False)
    g = _gate(engine)
    await g.bootstrap()

    g.note_start()
    await g.maybe_sleep()
    assert engine.sleeping is False

    g.note_end()
    await g.maybe_sleep()
    assert engine.sleeping is True


async def test_maybe_sleep_resleeps_an_engine_that_restarted_awake(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """BUG-118: the engine container restarts without the gate noticing and
    comes back awake while the gate still caches `asleep`. The idle tick must
    read the engine, not the cache, or the 20 GB is held forever."""
    monkeypatch.setattr(gate_mod, "SLEEP_ON_START", True)
    monkeypatch.setattr(gate_mod, "IDLE_SECONDS", 0.0)
    engine = FakeEngine(sleeping=False)
    g = _gate(engine)
    await g.bootstrap()
    assert g.status()["asleep"] is True

    engine.sleeping = False  # restarted: weights back on the GPU

    await g.maybe_sleep()

    assert engine.sleeping is True
    assert g.status()["asleep"] is True
    assert g.status()["sleeps"] == 2
    assert g.status()["wakes"] == 0


async def test_maybe_sleep_records_a_restarted_engine_but_waits_for_the_idle_window(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(gate_mod, "SLEEP_ON_START", True)
    monkeypatch.setattr(gate_mod, "IDLE_SECONDS", 300.0)
    engine = FakeEngine(sleeping=False)
    g = _gate(engine)
    await g.bootstrap()
    engine.sleeping = False

    await g.maybe_sleep()

    assert g.status()["asleep"] is False
    assert engine.calls.count("/sleep") == 1  # the startup sleep only


async def test_maybe_sleep_leaves_a_still_sleeping_engine_alone(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(gate_mod, "SLEEP_ON_START", True)
    monkeypatch.setattr(gate_mod, "IDLE_SECONDS", 0.0)
    engine = FakeEngine(sleeping=False)
    g = _gate(engine)
    await g.bootstrap()

    await g.maybe_sleep()

    assert engine.calls.count("/sleep") == 1
    assert g.status()["asleep"] is True
    assert g.status()["sleeps"] == 1


async def test_maybe_sleep_keeps_the_cache_when_the_engine_is_unreachable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Mid-restart the engine refuses connections; that is no evidence either way."""
    monkeypatch.setattr(gate_mod, "SLEEP_ON_START", True)
    monkeypatch.setattr(gate_mod, "IDLE_SECONDS", 0.0)
    engine = FakeEngine(sleeping=False)
    g = _gate(engine)
    await g.bootstrap()

    def refuse(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("engine restarting", request=request)

    g._client = httpx.AsyncClient(transport=httpx.MockTransport(refuse))

    await g.maybe_sleep()

    assert g.status()["asleep"] is True
    assert g.status()["sleeps"] == 1


async def test_maybe_sleep_does_not_sleep_under_a_request_admitted_during_the_recheck(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(gate_mod, "SLEEP_ON_START", True)
    monkeypatch.setattr(gate_mod, "IDLE_SECONDS", 0.0)
    engine = FakeEngine(sleeping=False)
    g = _gate(engine)
    await g.bootstrap()
    engine.sleeping = False

    def admit_during_probe(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/is_sleeping":
            g.note_start()
        return engine.handler(request)

    g._client = httpx.AsyncClient(transport=httpx.MockTransport(admit_during_probe))

    await g.maybe_sleep()

    assert engine.calls.count("/sleep") == 1  # the startup sleep only
    assert g.status()["asleep"] is False


async def test_maybe_sleep_is_a_noop_when_sleep_unsupported() -> None:
    engine = FakeEngine(supports_sleep=False)
    g = _gate(engine)
    await g.bootstrap()

    await g.maybe_sleep()

    assert "/sleep" not in engine.calls


# --- passthrough policy ---------------------------------------------------


def test_liveness_paths_are_excluded_from_waking() -> None:
    """webapp's /health probes Voxtral via GET /v1/models, and iOS polls
    that before onboarding. Waking a 20 GB model for a reachability check
    would defeat the gate entirely."""
    assert "/v1/models" in gate_mod.NO_WAKE_PATHS
    assert "/health" in gate_mod.NO_WAKE_PATHS
    assert "/v1/audio/speech" not in gate_mod.NO_WAKE_PATHS


# --- sleep/wake races -----------------------------------------------------


class SlowSleepEngine(FakeEngine):
    """Holds /sleep open until released, so a request can land mid-sleep."""

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.sleep_started = asyncio.Event()
        self.release_sleep = asyncio.Event()

    async def async_handler(self, request: httpx.Request) -> httpx.Response:
        if request.url.path == "/sleep":
            self.sleep_started.set()
            await self.release_sleep.wait()
        return self.handler(request)


def _slow_gate(engine: SlowSleepEngine) -> EngineGate:
    client = httpx.AsyncClient(transport=httpx.MockTransport(engine.async_handler))
    return EngineGate(client)


async def test_request_during_idle_sleep_rewakes_the_engine(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A request admitted while /sleep is in flight must not be forwarded
    to an engine that is about to be asleep."""
    monkeypatch.setattr(gate_mod, "SLEEP_ON_START", False)
    monkeypatch.setattr(gate_mod, "IDLE_SECONDS", 0.0)
    engine = SlowSleepEngine(sleeping=False)
    g = _slow_gate(engine)
    await g.bootstrap()

    sleeper = asyncio.create_task(g.maybe_sleep())
    await engine.sleep_started.wait()
    waker = asyncio.create_task(g.ensure_awake())
    await asyncio.sleep(0)
    engine.release_sleep.set()
    await asyncio.gather(sleeper, waker)

    assert engine.sleeping is False
    assert engine.calls.count("/wake_up") == 1


async def test_request_during_startup_sleep_rewakes_the_engine(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(gate_mod, "SLEEP_ON_START", True)
    engine = SlowSleepEngine(sleeping=False)
    g = _slow_gate(engine)

    booter = asyncio.create_task(g.bootstrap())
    await engine.sleep_started.wait()
    waker = asyncio.create_task(g.ensure_awake())
    await asyncio.sleep(0)
    engine.release_sleep.set()
    await asyncio.gather(booter, waker)

    assert engine.sleeping is False
    assert engine.calls.count("/wake_up") == 1
