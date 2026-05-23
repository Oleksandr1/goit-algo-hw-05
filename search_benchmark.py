import timeit
import json
from pathlib import Path

BASE_DIR = Path(__file__).parent

with open(BASE_DIR / "стаття1.txt", encoding="cp1251") as f:
    text1 = f.read()
with open(BASE_DIR / "стаття2.txt", encoding="cp1251") as f:
    text2 = f.read()

# ── Кнут-Морріс-Пратт ───────────────────────────────────────
def kmp_search(text, pattern):
    n, m = len(text), len(pattern)
    if m == 0:
        return 0
    # Префікс-функція
    lps = [0] * m
    length = 0
    i = 1
    while i < m:
        if pattern[i] == pattern[length]:
            length += 1
            lps[i] = length
            i += 1
        else:
            if length != 0:
                length = lps[length - 1]
            else:
                lps[i] = 0
                i += 1
    # Пошук
    i = 0
    j = 0
    while i < n:
        if pattern[j] == text[i]:
            i += 1
            j += 1
        if j == m:
            return i - j
        elif i < n and pattern[j] != text[i]:
            if j != 0:
                j = lps[j - 1]
            else:
                i += 1
    return -1

# ── Боєр-Мур ────────────────────────────────────────────────
def bm_search(text, pattern):
    n, m = len(text), len(pattern)
    if m == 0:
        return 0
    bad_char = {}
    for k in range(m):
        bad_char[pattern[k]] = k
    s = 0
    while s <= n - m:
        j = m - 1
        while j >= 0 and pattern[j] == text[s + j]:
            j -= 1
        if j < 0:
            return s
        bc = bad_char.get(text[s + j], -1)
        s += max(1, j - bc)
    return -1

# ── Рабін-Карп ──────────────────────────────────────────────
def rk_search(text, pattern, base=256, mod=101):
    n, m = len(text), len(pattern)
    if m == 0:
        return 0
    h = pow(base, m - 1, mod)
    p_hash = 0
    t_hash = 0
    for k in range(m):
        p_hash = (base * p_hash + ord(pattern[k])) % mod
        t_hash = (base * t_hash + ord(text[k])) % mod
    for i in range(n - m + 1):
        if p_hash == t_hash:
            if text[i:i + m] == pattern:
                return i
        if i < n - m:
            t_hash = (base * (t_hash - ord(text[i]) * h) + ord(text[i + m])) % mod
            if t_hash < 0:
                t_hash += mod
    return -1

# ── Тестові підрядки ────────────────────────────────────────
existing_sub1 = "жадібний алгоритм"
fake_sub1     = "сива жаба"
existing_sub2 = "структури даних"
fake_sub2     = "космічний лис"

REPEAT = 1000
algorithms = [
    ("KMP",         kmp_search),
    ("Boyer-Moore", bm_search),
    ("Rabin-Karp",  rk_search),
]

def bench(text, pattern):
    results = {}
    for name, func in algorithms:
        found = func(text, pattern)
        t = timeit.timeit(lambda func=func, text=text, pattern=pattern: func(text, pattern), number=REPEAT)
        results[name] = {"time_ms": round(t * 1000, 3), "found": found}
    return results

cases = [
    ("Стаття 1", text1, existing_sub1, "існуючий"),
    ("Стаття 1", text1, fake_sub1,     "вигаданий"),
    ("Стаття 2", text2, existing_sub2, "існуючий"),
    ("Стаття 2", text2, fake_sub2,     "вигаданий"),
]

print("=" * 62)
print("  ПОРІВНЯННЯ АЛГОРИТМІВ ПОШУКУ ПІДРЯДКА")
print("=" * 62)

totals = {name: 0.0 for name, _ in algorithms}
report_rows = []

for article, text, pattern, kind in cases:
    print(f"\n📄 {article} | «{pattern}» ({kind})")
    print("-" * 58)
    res  = bench(text, pattern)
    best = min(res, key=lambda k: res[k]["time_ms"])
    for name, data in res.items():
        status = f"pos {data['found']}" if data['found'] >= 0 else "не знайдено"
        mark   = " ← НАЙШВИДШИЙ" if name == best else ""
        print(f"  {name:<15} {data['time_ms']:>10.3f} ms  [{status}]{mark}")
        totals[name] += data["time_ms"]
    report_rows.append((article, pattern, kind, res, best))

print("\n" + "=" * 62)
print("  ЗАГАЛЬНИЙ ПІДСУМОК")
print("=" * 62)
overall_best = min(totals, key=totals.get)
for name, total in totals.items():
    mark = " ← НАЙШВИДШИЙ ЗАГАЛОМ" if name == overall_best else ""
    print(f"  {name:<15} {total:>10.3f} ms{mark}")

summary = {
    "cases": [
        {"article": art, "pattern": pat, "kind": kind, "results": res, "best": best}
        for art, pat, kind, res, best in report_rows
    ],
    "totals_ms": totals,
    "overall_best": overall_best,
}
with open(BASE_DIR / "results.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, ensure_ascii=False, indent=2)
print("\n✅ results.json збережено")
