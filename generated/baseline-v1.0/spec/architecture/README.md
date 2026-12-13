# B – Architektúra výseku BS-01

Výsek pokrýva kroky 1–4 z § 5.2.6. Snímač a bránu zastupuje lokálny HTTP klient. Backend prijme jedno meranie vibrácií v mm/s, priradí ho k zariadeniu a času, porovná ho s limitom a sprístupní prípadné upozornenie v odpovedi API. Uložené meranie obsahuje výsledok spracovania, takže brána môže zopakovať požiadavku po chybe prenosu.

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

Podklad · [AIS.pdf](../../../../AIS.pdf), § 5.2, § 6.11–6.13 a § 8.1.
