# ADR-03 – Upozornenie pri treťom prekročení v sérii

Stav · proposed  
Vlastník · Softvérový architekt  
Verzia · 1.1  
Zmena · CH-01

## Kontext

Jednorazové prekročenie môže súvisieť s krátkym výkyvom. Experiment požaduje tri po sebe nasledujúce prekročenia, aby sa obmedzili upozornenia na krátke výkyvy.

## Zvažované možnosti

- Každé prekročenie poskytuje okamžitý podnet aj pri krátkom výkyve.
- Jedno upozornenie pri treťom prekročení filtruje prvé dva výkyvy a ďalšie merania jednej série nepridávajú nové upozornenia.
- Časové okno by vyžadovalo pravidlá pre nepravidelné a oneskorené merania.

## Riešenie

Použiť poradie prvého úspešného uloženia meraní pre každé zariadenie. Upozornenie vznikne iba pri treťom prekročení v neprerušenej sérii. Platná hodnota na limite alebo pod limitom ukončí sériu. Opakovanie, konflikt, neplatná požiadavka ani meranie iného zariadenia sériu nemenia. V transakcii sa vyhodnotia príznaky posledných najviac troch uložených meraní daného zariadenia. To stačí rozlíšiť dĺžky pred aktuálnym meraním 0, 1, 2 a aspoň 3.

## Dôsledky

Upozornenie príde najskôr pri treťom nadlimitnom meraní. Poradie nezávisí od času snímača a pravidlo nepredpokladá maximálny čas medzi meraniami. Záznamy používajú pôvodnú klasifikáciu `above_limit` platnú pri uložení. Aj po reštarte alebo zmene limitu história vstupuje do vyhodnotenia so svojou pôvodnou klasifikáciou. Pri otvorení databázy z v1.0 sa existujúce odpovede pri opakovaní zachovajú a nové merania použijú v1.1 nad uloženou históriou. Pre porovnanie verzií použite samostatné prázdne databázy.

Väzby · R-02, BR-03, BR-05, AC-10 až AC-13, C-01, [UML sekvencia](../architecture/sequence.puml).
