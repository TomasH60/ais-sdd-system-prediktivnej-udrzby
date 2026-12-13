# C – Slovník domény

| Pojem | Význam vo výseku |
| --- | --- |
| Zariadenie | Monitorovaný stroj zastúpený stabilným ID a vlastným limitom. |
| Meranie | Jedna hodnota vibrácií v mm/s s globálne jedinečným `measurement_id`, identifikáciou zariadenia a časom merania v UTC. |
| Limit vibrácií | Kladná hodnota v mm/s z konfigurácie zariadenia načítanej pri spustení. Demonštračné hodnoty sa používajú iba na overenie správania. |
| Prekročenie | Nameraná hodnota je striktne väčšia než limit. |
| Upozornenie | Uložený podnet s identifikátorom, odkazom na spúšťacie meranie, zariadením, časom, popisom odchýlky a odporúčaním. |
| Opakovanie požiadavky | Použitie rovnakého ID a rovnakého normalizovaného obsahu. Číselné hodnoty sa porovnajú po konverzii na konečné číslo IEEE 754 binary64. |
| Séria prekročení | Neprerušený sled nových nadlimitných meraní jedného zariadenia v poradí prvého úspešného uloženia. |
