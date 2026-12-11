# Notepad Markdown Browse Mode

Dodatak za NVDA čitač ekrana koji omogućava standardni režim pregledavanja (virtuelni bafer) i brzu navigaciju unutar Markdown dokumenata uređivanih u Microsoft Notepadu.

## Kompatibilnost

* Verzija NVDA-e: 2019.3 i novije
* Windows Notepad: Kompatibilan sa starijim verzijama (koje koriste klasu kontrole `Edit`) i modernim izdanjima Windowsa 11 (koja koriste klasu kontrole `RichEditD2DPT`).

## Preduslov za moderni Notepad (Windows 11)

Za korisnike koji koriste novije verzije Windows 11 Notepada sa ugrađenom podrškom za Markdown:
Morate postaviti režim prikaza na Syntax da bi komande režima pregledavanja radile ispravno.

1. Otvorite dokument sa ekstenzijom .md (opcija menija Markdown pojavljuje se samo kada je otvoren `.md` fajl).
2. Idite na traku menija: View > Markdown.
3. Odaberite i označite Syntax.

### Važno

Kod novijih verzija Windows 11 Notepada, elementi režima pregledavanja ne mogu se parsirati niti navigirati ako Notepad ostane u formatiranom prikazu ili standardnom prikazu sirovog teksta.

## Mogućnosti i prečice za navigaciju

Kada je režim pregledavanja omogućen, možete komunicirati s dokumentom koristeći brzu navigaciju jednim tasterom:

* H / Shift+H | Prelazak na sljedeći / prethodni naslov (bilo koji nivo);
* 1 do 6 / Shift+1 do 6 | Prelazak na sljedeći / prethodni naslov na navedenom nivou (od 1 do 6);
* K / Shift+K | Prelazak na sljedeći / prethodni link;
* Q / Shift+Q | Prelazak na sljedeći / prethodni blok citata;
* L / Shift+L | Prelazak na sljedeću / prethodnu listu;
* I / Shift+I | Prelazak na sljedeću / prethodnu stavku liste.

### Dijalog liste elemenata

Pritisnite NVDA+F7 dok ste u režimu pregledavanja da biste otvorili dijalog Liste elemenata. Ovo vam omogućava da pregledate i direktno skočite na:
- Naslove
- Linkove
- Blokove citata
- Liste
