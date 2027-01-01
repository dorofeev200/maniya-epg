#!/usr/bin/env python3
"""Обновление epg.xml.gz (XMLTV).

Источник — переменная окружения EPG_URL (в Actions — секрет репозитория).
Скачивает во временный файл, проверяет gzip/XMLTV/каналы и заменяет epg.xml.gz
только если проверка прошла и содержимое изменилось.
"""
import gzip
import os
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "epg.xml.gz")
MIN_BYTES = 100 * 1024
MAX_BYTES = 90 * 1024 * 1024
MIN_CHANNELS = 100


def download(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "maniya-epg/1.0"})
    with urllib.request.urlopen(req, timeout=300) as r, open(dest, "wb") as f:
        while True:
            chunk = r.read(1024 * 1024)
            if not chunk:
                break
            f.write(chunk)


def validate(path):
    size = os.path.getsize(path)
    if not (MIN_BYTES <= size <= MAX_BYTES):
        raise ValueError("размер вне границ: %d" % size)
    channels = 0
    root_seen = False
    with gzip.open(path, "rb") as gz:
        for event, elem in ET.iterparse(gz, events=("start", "end")):
            if not root_seen:
                root_seen = True
                if elem.tag != "tv":
                    raise ValueError("корень не <tv>: %r" % elem.tag)
                continue
            if event == "end" and elem.tag == "channel":
                channels += 1
            if event == "end" and elem.tag == "programme":
                elem.clear()
    if channels < MIN_CHANNELS:
        raise ValueError("каналов слишком мало: %d" % channels)
    return {"size": size, "channels": channels}


def same(a, b):
    if os.path.getsize(a) != os.path.getsize(b):
        return False
    with open(a, "rb") as fa, open(b, "rb") as fb:
        while True:
            ca = fa.read(1024 * 1024)
            cb = fb.read(1024 * 1024)
            if ca != cb:
                return False
            if not ca:
                return True


def main():
    url = os.environ.get("EPG_URL", "").strip()
    if not url:
        print("EPG_URL не задан", file=sys.stderr)
        return 2
    with tempfile.TemporaryDirectory() as td:
        tmp = os.path.join(td, "epg.xml.gz.new")
        download(url, tmp)
        info = validate(tmp)
        print("EPG OK:", info)
        if os.path.exists(OUT) and same(OUT, tmp):
            print("без изменений")
            return 0
        with open(tmp, "rb") as src, open(OUT + ".tmp", "wb") as dst:
            while True:
                chunk = src.read(1024 * 1024)
                if not chunk:
                    break
                dst.write(chunk)
        os.replace(OUT + ".tmp", OUT)
        print("epg.xml.gz обновлён")
    return 0


if __name__ == "__main__":
    sys.exit(main())
