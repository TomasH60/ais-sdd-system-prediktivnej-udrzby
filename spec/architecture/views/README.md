# B – Architektúra výseku BS-01

Výsek pokrýva kroky 1–4 z § 5.2.6. Snímač a bránu zastupuje lokálny HTTP klient. Backend prijme jedno meranie vibrácií v mm/s, priradí ho k zariadeniu a času, porovná ho s limitom a sprístupní prípadné upozornenie v odpovedi API. Po zmene CH-01 rozhoduje aj história po sebe nasledujúcich prekročení jedného zariadenia. Uložené meranie obsahuje výsledok spracovania, takže brána môže zopakovať požiadavku po chybe prenosu.

| Pohľad | Artefakt | Čo zachytáva |
| --- | --- | --- |
| ArchiMate – motivácia | [motivation.puml](motivation.puml) | Impulz, stakeholderov, cieľ, schopnosť, výstup a požiadavku. |
| UML – kontext a komponenty | [components.puml](components.puml) | Hranicu lokálneho výseku a napojenie na časti cieľovej architektúry. |
| UML – sekvencia | [sequence.puml](sequence.puml) | Transakciu merania, rozhodnutie o upozornení a opakovanie požiadavky. |

Zber cez IO-Link a MQTT, TLS a autentifikácia na produkčnom rozhraní, webové doručenie adresátovi, detekcia výpadkov, posúdenie upozornenia človekom, zásahy a analytika trendov patria do nadväzujúcich častí cieľovej architektúry. Výsek používa ukážkové limity a jedno konfiguračné prostredie. Prípadné odstavenie zariadenia je rozhodnutie človeka podľa BS-01.

| Kvalita | Kritérium výseku |
| --- | --- |
| NFR-01 – Integrita a dohľadateľnosť | Každé uložené meranie má konzistentný uložený výsledok. Opakované požiadavky po reštarte vracajú pôvodný výsledok. |
| NFR-02 – Lokálna izolácia | Ukážkový server počúva výhradne na IPv4 loopback `127.0.0.1`. |

Podklad · [AIS.pdf](../../../AIS.pdf), § 5.2, § 6.11–6.13 a § 8.1.

## Pilot v2.0

[Pohľad komponentov](pilot-components.puml) rozširuje lokálny výsek o web s piatimi scenármi, role a spoločné úložisko. [Pracovné postupy](pilot-workflows.puml) zobrazujú nadväznosť zistenia, zásahu, hodnotenia a konfigurácie aj životný cyklus incidentu. [Motivácia](../../business/scenarios/pilot.md) mapuje cieľ a používateľský príbeh každého scenára. Priame väzby zobrazuje [ArchiMate pohľad pilotu](pilot-motivation.puml).

Pilot eviduje hodnotu z jedného vibračného bodu na zariadenie. Fyzické úkony nad strojom prebiehajú mimo aplikácie a pilot uchová ich záznamy. Periodická kontrola sleduje čas prijatia dát a fyzikálne maximum podľa zariadenia. Lokálna rola je zvolená v prepínači, pričom server kontroluje povolené operácie a stav. Výpočty reportu používajú evidované záznamy a zadané prevádzkové hodiny. Prechody stavov a merania sa ukladajú v SQLite.

Rozšírenie pokrýva používateľské pracovné postupy z § 5.2–5.6 [AIS.pdf](../../../AIS.pdf). Rozsah pilotu a rozdiely oproti nasadeniu opisuje [ADR-04](../decisions/ADR-04.md).
