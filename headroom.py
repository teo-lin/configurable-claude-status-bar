"""Status line bar hr:1.2M██░░░░░░░░ — full bar = tokens Headroom saw, filled = tokens saved."""

import json
import os

LEDGER_PATH = os.path.expanduser('~/.headroom/savings_events.jsonl')
CACHE_PATH = os.path.expanduser('~/.headroom/.statusline-cache.json')

RESET = '\033[0m'
BOLD = '\033[1m'
DIM = '\033[2m'
GREEN = '\033[32m'
GREEN_BACKGROUND = '\033[42m'
BLACK = '\033[30m'


def read_totals(ledger_path=LEDGER_PATH, cache_path=CACHE_PATH):
    try:
        stat = os.stat(ledger_path)
    except OSError:
        return None
    key = [stat.st_mtime_ns, stat.st_size]
    try:
        with open(cache_path) as f:
            cached = json.load(f)
        if cached.get('key') == key:
            return cached['saved'], cached['before']
    except Exception:
        pass

    saved = before = 0
    try:
        with open(ledger_path, encoding='utf-8') as f:
            for line in f:
                try:
                    event = json.loads(line)
                    event_saved = int(event.get('saved') or 0)
                except Exception:
                    continue
                # Same rule as `headroom savings`: events with no saving only count toward new-input totals.
                if event_saved <= 0:
                    continue
                saved += event_saved
                before += int(event.get('before') or 0)
    except OSError:
        return None

    try:
        with open(cache_path, 'w') as f:
            json.dump({'key': key, 'saved': saved, 'before': before}, f)
    except OSError:
        pass
    return saved, before


def format_millions(tokens):
    millions = tokens / 1_000_000
    if millions >= 10:
        return f"{millions:.0f}M"
    if millions >= 0.1 or tokens == 0:
        return f"{millions:.1f}M"
    return f"{millions:.2f}M"


def savings_bar(saved, before, width=10):
    filled = round(width * saved / before) if before > 0 else 0
    filled = max(0, min(width, filled))
    label = format_millions(saved)[:width]
    cells = []
    for i in range(width):
        is_filled = i < filled
        if i < len(label):
            style = f"{GREEN_BACKGROUND}{BLACK}{BOLD}" if is_filled else f"{GREEN}{BOLD}"
            cells.append(f"{style}{label[i]}{RESET}")
        elif is_filled:
            cells.append(f"{GREEN}█{RESET}")
        else:
            cells.append(f"{DIM}░{RESET}")
    return ''.join(cells)


def status_part(width=10):
    totals = read_totals()
    if not totals or totals[1] <= 0:
        return ''
    saved, before = totals
    return f"{DIM}hr:{RESET}{savings_bar(saved, before, width)}"
