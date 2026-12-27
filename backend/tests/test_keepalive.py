import importlib
import logging
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from apps.common import keepalive

URL = "https://portfolio-api.onrender.com"


@pytest.fixture(autouse=True)
def _clean_keepalive():
    keepalive.stop()
    yield
    keepalive.stop()


@pytest.fixture
def local_server():
    """Haqiqiy HTTP server: kelgan so'rovlarni yozib boradi."""
    hits: list[dict] = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            hits.append({"path": self.path, "agent": self.headers.get("User-Agent")})
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ok")

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}", hits
    server.shutdown()
    server.server_close()


def _wait_for(predicate, timeout=5.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if predicate():
            return True
        time.sleep(0.02)
    return False


# --- /healthz -----------------------------------------------------------------------------------


def test_healthz_is_public_cheap_and_never_touches_the_database(client, django_assert_num_queries):
    with django_assert_num_queries(0):
        response = client.get("/healthz")
    assert response.status_code == 200
    assert response.content == b"ok"
    assert "no-cache" in response["Cache-Control"]
    assert client.head("/healthz").status_code == 200
    assert client.post("/healthz").status_code == 405


# --- yoqilish shartlari -------------------------------------------------------------------------


@pytest.mark.parametrize("env", [{}, {"RENDER_EXTERNAL_URL": ""}, {"RENDER_EXTERNAL_URL": "  "}])
def test_does_nothing_outside_render(env):
    assert keepalive.read_config(env) is None
    assert keepalive.start(env) is None


@pytest.mark.parametrize("value", ["0", "false", "FALSE", "off", "Off", "no"])
def test_can_be_switched_off(value):
    env = {"RENDER_EXTERNAL_URL": URL, "KEEPALIVE": value}
    assert keepalive.read_config(env) is None
    assert keepalive.start(env) is None


@pytest.mark.parametrize(
    "url", ["file:///etc/passwd", "ftp://example.com", "portfolio-api.onrender.com"]
)
def test_only_http_urls_are_accepted(url, caplog):
    with caplog.at_level(logging.WARNING):
        assert keepalive.read_config({"RENDER_EXTERNAL_URL": url}) is None
    assert "http(s) emas" in caplog.text


def test_pings_the_public_url_not_localhost():
    config = keepalive.read_config({"RENDER_EXTERNAL_URL": URL + "/"})
    assert config.url == "https://portfolio-api.onrender.com/healthz"
    assert (config.interval, config.first_delay) == (600, 60)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("600", 600),
        ("5", 5),
        ("1", 5),
        ("0", 5),
        ("-30", 5),
        ("840", 840),
        ("99999", 840),
        ("90.5", 90.5),
    ],
)
def test_interval_is_clamped_to_5_840_seconds(raw, expected):
    config = keepalive.read_config({"RENDER_EXTERNAL_URL": URL, "KEEPALIVE_INTERVAL": raw})
    assert config.interval == expected


def test_garbage_settings_fall_back_to_defaults_instead_of_crashing(caplog):
    env = {
        "RENDER_EXTERNAL_URL": URL,
        "KEEPALIVE_INTERVAL": "tez-tez",
        "KEEPALIVE_FIRST_DELAY": "x",
    }
    with caplog.at_level(logging.WARNING):
        config = keepalive.read_config(env)
    assert (config.interval, config.first_delay) == (600, 60)
    assert "son emas" in caplog.text


def test_first_delay_is_configurable_and_bounded():
    def delay(raw):
        env = {"RENDER_EXTERNAL_URL": URL, "KEEPALIVE_FIRST_DELAY": raw}
        return keepalive.read_config(env).first_delay

    assert delay("2") == 2
    assert delay("-5") == 0
    assert delay("100000") == 840


# --- oqim ---------------------------------------------------------------------------------------


def test_start_runs_one_daemon_thread_per_process_and_logs_once(capsys):
    env = {"RENDER_EXTERNAL_URL": URL, "KEEPALIVE_FIRST_DELAY": "600"}
    thread = keepalive.start(env)
    assert thread is not None and thread.daemon and thread.name == "keepalive"
    assert keepalive.start(env) is None  # ikkinchi marta ochilmaydi
    out = capsys.readouterr().out
    assert (
        out.count(
            "[keepalive] yoqildi: https://portfolio-api.onrender.com/healthz har 600 soniyada"
        )
        == 1
    )


def test_stop_ends_the_thread_and_allows_a_restart():
    env = {"RENDER_EXTERNAL_URL": URL, "KEEPALIVE_FIRST_DELAY": "600"}
    thread = keepalive.start(env)
    keepalive.stop()
    assert not thread.is_alive()
    assert keepalive.start(env) is not None


def test_loop_sends_periodic_healthz_requests_with_keepalive_user_agent(local_server):
    base, hits = local_server
    stop = threading.Event()
    config = keepalive.Config(url=base + "/healthz", interval=0.05, first_delay=0)
    worker = threading.Thread(target=keepalive._loop, args=(config, stop), daemon=True)
    worker.start()
    assert _wait_for(lambda: len(hits) >= 3)
    stop.set()
    worker.join(2)
    assert not worker.is_alive()
    assert {hit["path"] for hit in hits} == {"/healthz"}
    assert {hit["agent"] for hit in hits} == {"keepalive"}


def test_unreachable_address_only_logs_warnings_and_keeps_trying(caplog):
    stop = threading.Event()
    # 127.0.0.1:1 da hech kim tinglamaydi: ulanish rad etiladi.
    config = keepalive.Config(url="http://127.0.0.1:1/healthz", interval=0.05, first_delay=0)
    worker = threading.Thread(target=keepalive._loop, args=(config, stop), daemon=True)
    with caplog.at_level(logging.WARNING):
        worker.start()
        assert _wait_for(lambda: caplog.text.count("ping muvaffaqiyatsiz") >= 2)
        assert worker.is_alive()  # xatodan keyin ham ishlashda davom etadi
        stop.set()
        worker.join(2)
    assert not worker.is_alive()


def test_http_error_status_is_handled_like_a_network_error(caplog):
    class Broken(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(503)
            self.end_headers()

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Broken)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        stop = threading.Event()
        config = keepalive.Config(
            url=f"http://127.0.0.1:{server.server_port}/healthz", interval=0.05, first_delay=0
        )
        worker = threading.Thread(target=keepalive._loop, args=(config, stop), daemon=True)
        with caplog.at_level(logging.WARNING):
            worker.start()
            assert _wait_for(lambda: "HTTPError" in caplog.text)
            assert worker.is_alive()
            stop.set()
            worker.join(2)
    finally:
        server.shutdown()
        server.server_close()


# --- wsgi ulanishi ------------------------------------------------------------------------------


def test_wsgi_starts_keepalive_only_on_render(monkeypatch):
    import config.wsgi as wsgi

    monkeypatch.delenv("RENDER_EXTERNAL_URL", raising=False)
    importlib.reload(wsgi)
    assert keepalive._thread is None

    monkeypatch.setenv("RENDER_EXTERNAL_URL", URL)
    monkeypatch.setenv("KEEPALIVE_FIRST_DELAY", "600")
    importlib.reload(wsgi)
    assert keepalive._thread is not None and keepalive._thread.is_alive()
