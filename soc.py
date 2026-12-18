#!/usr/bin/env python3
"""soc-simulator - SOC L1 alarm triyajı alıştırması (terminal).

Her senaryoda bir alarm görürsün; kararın: TP (gerçek tehdit/yükselt) , FP (yanlış alarm) .
Doğru cevaptan sonra gerekçe gösterilir. Tamamen çevrimdışı; sadece standart kütüphane.
Senaryolar `scenarios.json` içindedir; kendi senaryolarını ekleyebilirsin.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

DECISIONS = {"E": "ESCALATE", "F": "FALSE_POSITIVE"}
REQUIRED = {"id", "baslik", "alarm", "ipucu", "karar", "aciklama"}


def load_scenarios(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, list) or not data:
        raise ValueError("senaryo listesi boş veya geçersiz")
    seen = set()
    for s in data:
        if not isinstance(s, dict) or not REQUIRED <= set(s):
            raise ValueError(f"eksik alan: {s.get('id', '?') if isinstance(s, dict) else '?'}")
        if s["karar"] not in DECISIONS.values():
            raise ValueError(f"geçersiz karar: {s['id']}")
        if s["id"] in seen:
            raise ValueError(f"tekrar eden id: {s['id']}")
        seen.add(s["id"])
    return data


def parse_answer(text: str) -> str | None:
    t = text.strip().upper()
    if t in {"E", "ESCALATE", "TP", "Y", "YUKSELT", "YÜKSELT"}:
        return "ESCALATE"
    if t in {"F", "FP", "FALSE_POSITIVE", "K", "KAPAT"}:
        return "FALSE_POSITIVE"
    return None


def grade(scenario: dict, answer: str, used_hint: bool) -> int:
    if answer != scenario["karar"]:
        return 0
    return 1 if used_hint else 2


def run(scenarios: list[dict], inp, out, seed: int | None = None) -> tuple[int, int]:
    rng = random.Random(seed)
    order = scenarios[:]
    rng.shuffle(order)
    score = 0
    for n, s in enumerate(order, 1):
        print(f"\n--- Alarm {n}/{len(order)}: {s['baslik']} ---", file=out)
        print(s["alarm"], file=out)
        used_hint = False
        while True:
            print("Karar? [E]=Yükselt/gerçek tehdit  [F]=Yanlış alarm  [?]=ipucu (puanı düşürür)  [Q]=çık: ", end="", file=out, flush=True)
            line = inp.readline()
            if not line:
                return score, n - 1
            if line.strip().upper() == "Q":
                return score, n - 1
            if line.strip() == "?":
                used_hint = True
                print("İpucu:", s["ipucu"], file=out)
                continue
            ans = parse_answer(line)
            if ans:
                break
            print("Anlaşılmadı. E, F, ? veya Q yaz.", file=out)
        pts = grade(s, ans, used_hint)
        score += pts
        print(("DOĞRU" if pts else f"YANLIŞ (doğrusu: {s['karar']})") + f"  +{pts} puan", file=out)
        print("Gerekçe:", s["aciklama"], file=out)
    return score, len(order)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="SOC alarm triyajı alıştırması")
    ap.add_argument("--senaryo", type=Path, default=Path(__file__).with_name("scenarios.json"))
    ap.add_argument("--seed", type=int, help="sıra için sabit tohum")
    args = ap.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    try:
        sc = load_scenarios(args.senaryo)
    except (OSError, ValueError, RecursionError, json.JSONDecodeError) as exc:
        print(f"Hata: senaryolar yüklenemedi ({exc.__class__.__name__}).", file=sys.stderr)
        return 2
    score, answered = run(sc, sys.stdin, sys.stdout, args.seed)
    print(f"\nSonuç: {score}/{2 * len(sc)} puan, {answered}/{len(sc)} alarm cevaplandı.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
