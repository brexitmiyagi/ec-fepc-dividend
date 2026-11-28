# Shared loaders. Everything comes out of data/, nothing is typed in twice.
import os, csv
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data')

def facts():
    out = {}
    with open(os.path.join(DATA, 'key_facts.csv')) as f:
        for r in csv.DictReader(f):
            out[r['item']] = float(r['value'])
    return out

def rows(name):
    with open(os.path.join(DATA, name)) as f:
        return list(csv.DictReader(f))

def trm_on(date):
    # official TRM in force on a date (Banco de la Republica series via datos.gov.co)
    best = None
    for r in rows('trm_daily_banrep.csv'):
        if r['date'] <= date:
            best = float(r['cop_per_usd'])
    return best

def trm_avg(start, end):
    v = [float(r['cop_per_usd']) for r in rows('trm_daily_banrep.csv') if start <= r['date'] <= end]
    return sum(v) / len(v)
