"""Check del gate di pubblicazione: `python test_can_publish.py`.

Serve perché il bug che ha fermato il blog per 8 giorni era esattamente qui
(gate legato al giorno della settimana + cron in ritardo).
"""
import sys
import types
from datetime import date, timedelta

# blog_agent importa anthropic/requests solo per l'esecuzione vera: qui basta
# che l'import non esploda, il gate è una funzione pura.
for mod, attrs in (("anthropic", {"Anthropic": object}), ("requests", {})):
    if mod not in sys.modules:
        try:
            __import__(mod)
        except ImportError:
            sys.modules[mod] = types.SimpleNamespace(**attrs)

from blog_agent import MIN_DAYS_BETWEEN_POSTS, POSTS_PER_WEEK, can_publish

MON = date(2026, 12, 14)          # lunedì
WED, FRI, SAT = MON + timedelta(days=2), MON + timedelta(days=4), MON + timedelta(days=5)


def iso(*days):
    return [d.isoformat() + "T10:00:00+01:00" for d in days]


# blog vuoto -> si pubblica
assert can_publish([], today=WED)[0]

# pubblicato ieri -> troppo presto
assert not can_publish(iso(WED), today=WED + timedelta(days=1))[0]

# pubblicato 2 giorni fa -> si riparte
assert can_publish(iso(MON), today=WED)[0]

# 3 articoli nella settimana corrente -> stop fino a lunedì
assert not can_publish(iso(MON, WED, FRI), today=SAT)[0]

# ...ma la settimana dopo riparte, anche se l'ultimo è di 2 giorni prima
assert can_publish(iso(MON, WED, SAT), today=MON + timedelta(days=7))[0]

# il cron in ritardo di un giorno pubblica lo stesso (era il bug)
assert can_publish(iso(MON), today=WED + timedelta(days=1))[0]

# date sporche ignorate, non fanno crashare il run
assert can_publish(["", "non-una-data", None and ""], today=WED)[0]

assert (POSTS_PER_WEEK, MIN_DAYS_BETWEEN_POSTS) == (3, 2)
print("OK: gate di pubblicazione verificato")
