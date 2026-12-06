# SPDX-License-Identifier: MIT
# SPDX-FileNotice: Part of the Surface Studio addon.
"""Wpisuje do package.xml dane, których projekt nie może zgadnąć: e-mail opiekuna i adres repozytorium.

Indeks dodatków FreeCAD wymaga obu; do czasu utworzenia repozytorium package.xml ma w ich
miejscu znaczniki do uzupełnienia (e-mail „@example.invalid”, zakomentowane <url>).

Użycie (z katalogu głównego):
    python narzedzia/dane_publikacji.py --email adres@domena.pl --repo https://github.com/UZYTKOWNIK/SurfaceStudio [--galaz release]
"""
import argparse
import re
import sys
from pathlib import Path

MANIFEST = Path(__file__).resolve().parents[1] / 'package.xml'
ZNACZNIK_URL = re.compile(r'\n  <!-- Po utworzeniu publicznego repozytorium.*?-->', re.S)


def uzupelnij(tekst, email, repo, galaz):
    if not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email) or email.endswith('.invalid'):
        raise ValueError(f'Nieprawidłowy e-mail: {email}')
    if not re.fullmatch(r'https://github\.com/[\w.-]+/[\w.-]+', repo.rstrip('/')):
        raise ValueError(f'Oczekiwany adres https://github.com/<użytkownik>/<repozytorium>: {repo}')
    repo = repo.rstrip('/')
    tekst = re.sub(r'\n  <!-- Przed zgłoszeniem do indeksu:[^\n]*-->', '', tekst)
    tekst = re.sub(r'<maintainer email="[^"]*">', f'<maintainer email="{email}">', tekst)
    adresy = (f'\n  <url type="repository" branch="{galaz}">{repo}</url>'
              f'\n  <url type="bugtracker">{repo}/issues</url>'
              f'\n  <url type="readme">{repo}/blob/{galaz}/README.md</url>')
    tekst = re.sub(r'\n  <url [^\n]*</url>', '', tekst)   # ponowne uruchomienie zastępuje poprzednie adresy
    if ZNACZNIK_URL.search(tekst):
        return ZNACZNIK_URL.sub(lambda _: adresy, tekst)
    return tekst.replace('\n  <icon>', adresy + '\n  <icon>', 1)


def main():
    argumenty = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    argumenty.add_argument('--email', required=True)
    argumenty.add_argument('--repo', required=True)
    argumenty.add_argument('--galaz', default='release', help='gałąź śledzona przez indeks dodatków')
    a = argumenty.parse_args()
    try:
        MANIFEST.write_text(uzupelnij(MANIFEST.read_text(encoding='utf-8'), a.email, a.repo, a.galaz), encoding='utf-8')
    except ValueError as e:
        sys.exit(str(e))
    print('Uzupełniono', MANIFEST)


if __name__ == '__main__':
    main()
