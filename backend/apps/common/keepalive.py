"""Render'ning tekin web servisi uxlab qolmasligi uchun "keep-alive".

Tekin servis 15 daqiqa tashqi so'rovsiz qolsa uxlaydi (keyingi kirish ~1 daqiqa oladi). Bu modul
servis ishga tushgach fon oqimida har 10 daqiqada o'zining OCHIQ manzilidagi `/healthz`ga yengil
GET yuboradi (localhost'ga emas: aks holda Render uni tashqi trafik deb hisoblamaydi).

- Faqat Render'da: `RENDER_EXTERNAL_URL` bor bo'lsagina ishga tushadi. Lokal, testlar va
  `migrate`/`collectstatic` buyruqlarida hech narsa qilmaydi (`start()` faqat `config/wsgi.py`dan
  chaqiriladi, `manage.py` uni import qilmaydi).
- `/healthz` bazaga va tashqi xizmatlarga tegmaydi, shuning uchun ping Neon'ni ham uyg'otmaydi.
- Sozlamalar: `KEEPALIVE=0` (yoki false/off/no) o'chiradi; `KEEPALIVE_INTERVAL` (standart 600 s,
  5..840 s oralig'ida cheklanadi, ya'ni 15 daqiqalik uyqu chegarasidan oshmaydi);
  `KEEPALIVE_FIRST_DELAY` (standart 60 s: server ko'tarilib olsin).
- Gunicorn'da har worker `config.wsgi`ni o'zi import qiladi va o'z oqimini ochadi (3 worker =
  har 10 daqiqada 3 ta yengil so'rov). Bu zarar qilmaydi. `--preload` ishlatilsa oqim fork'dan
  keyin ochilmaydi: hozirgi Dockerfile `--preload` ishlatmaydi.
- Cheklov: usul faqat servis UYG'OQ bo'lganda ishlaydi. Render servisni o'zi qayta ishga tushirsa,
  oqim qaytadan boshlanadi; uxlab qolgan servisni bu usul uyg'otmaydi.
"""

from __future__ import annotations

import logging
import os
import threading
import urllib.request
from collections.abc import Mapping
from dataclasses import dataclass

logger = logging.getLogger(__name__)

PING_PATH = "/healthz"
DEFAULT_INTERVAL = 600  # 10 daqiqa
MIN_INTERVAL = 5
MAX_INTERVAL = 840  # 14 daqiqa: Render 15 daqiqa tashqi so'rovsiz qolgan servisni uxlatadi
DEFAULT_FIRST_DELAY = 60
MAX_FIRST_DELAY = MAX_INTERVAL
REQUEST_TIMEOUT = 30
USER_AGENT = "keepalive"
_OFF_VALUES = {"0", "false", "off", "no"}


@dataclass(frozen=True)
class Config:
    url: str
    interval: float
    first_delay: float


_lock = threading.Lock()
_stop = threading.Event()
_thread: threading.Thread | None = None


def _number(env: Mapping[str, str], name: str, default: float, low: float, high: float) -> float:
    """Son o'qiydi; noto'g'ri qiymat serverni yiqitmaydi (ogohlantirib, standartni oladi)."""
    raw = env.get(name, "").strip()
    if not raw:
        return default
    try:
        value = float(raw)
    except ValueError:
        logger.warning("[keepalive] %s=%r son emas, standart ishlatiladi: %s", name, raw, default)
        return default
    clamped = min(max(value, low), high)
    if clamped != value:
        logger.warning(
            "[keepalive] %s=%s %s..%s oralig'iga keltirildi: %s", name, raw, low, high, clamped
        )
    return clamped


def read_config(env: Mapping[str, str] | None = None) -> Config | None:
    """Sozlamani o'qiydi; keep-alive kerak bo'lmasa (Render emas yoki o'chirilgan) `None`."""
    env = os.environ if env is None else env
    base = env.get("RENDER_EXTERNAL_URL", "").strip().rstrip("/")
    if not base:
        return None
    if env.get("KEEPALIVE", "").strip().lower() in _OFF_VALUES:
        return None
    if not base.startswith(("http://", "https://")):
        # urlopen file:// va ftp:// ni ham ochadi; faqat http(s) ruxsat.
        logger.warning("[keepalive] RENDER_EXTERNAL_URL http(s) emas, o'chirildi")
        return None
    return Config(
        url=base + PING_PATH,
        interval=_number(env, "KEEPALIVE_INTERVAL", DEFAULT_INTERVAL, MIN_INTERVAL, MAX_INTERVAL),
        first_delay=_number(env, "KEEPALIVE_FIRST_DELAY", DEFAULT_FIRST_DELAY, 0, MAX_FIRST_DELAY),
    )


def ping(url: str, timeout: float = REQUEST_TIMEOUT) -> int:
    """Bitta GET yuboradi va HTTP status qaytaradi (4xx/5xx va tarmoq xatosi istisno ko'taradi)."""
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="GET")  # noqa: S310
    with urllib.request.urlopen(request, timeout=timeout) as response:  # noqa: S310 (read_config http(s) ni tekshiradi)
        response.read(1024)
        return response.status


def _loop(config: Config, stop: threading.Event) -> None:
    if stop.wait(config.first_delay):
        return
    while True:
        try:
            status = ping(config.url)
        except (
            Exception
        ) as exc:  # tarmoq xatosi serverni yiqitmasligi kerak, keyingi urinish davom etadi
            logger.warning("[keepalive] ping muvaffaqiyatsiz (%s): %s", type(exc).__name__, exc)
        else:
            logger.debug("[keepalive] ping %s: %s", config.url, status)
        if stop.wait(config.interval):
            return


def start(env: Mapping[str, str] | None = None) -> threading.Thread | None:
    """Fon oqimini ishga tushiradi. Bir jarayonda faqat bir marta; kerak bo'lmasa `None`."""
    global _thread
    config = read_config(env)
    if config is None:
        return None
    with _lock:
        if _thread is not None and _thread.is_alive():
            return None
        _stop.clear()
        _thread = threading.Thread(
            target=_loop, args=(config, _stop), name="keepalive", daemon=True
        )
        _thread.start()
    print(f"[keepalive] yoqildi: {config.url} har {config.interval:g} soniyada", flush=True)
    return _thread


def stop(timeout: float = 5) -> None:
    """Oqimni to'xtatadi (testlar uchun; production'da daemon oqim jarayon bilan tugaydi)."""
    global _thread
    with _lock:
        thread, _thread = _thread, None
    _stop.set()
    if thread is not None:
        thread.join(timeout)
