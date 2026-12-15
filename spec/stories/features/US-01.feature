# Kľúčové slová Gherkin sú v angličtine, kroky v slovenčine.
# Prevedené zo spec/scenarios/bs-01.yaml v1.1 a spec/scenarios/pilot.yaml v2.0 bez zmeny významu.
# Stav: proposed. Význam potvrdzuje vlastník požiadavky.
Feature: Monitoring vibrácií a posúdenie upozornenia (BS-01)

  # Východiskové podmienky scenárov AC-01 až AC-13 (defaults zo scenarios/bs-01.yaml v1.1)
  Background:
    Given CNC-ISEL má limit 4.5 mm/s a CNC-KONECNY má limit 7.0 mm/s
    And databáza je pre každý scenár prázdna

  @AC-01 @R-01 @R-02
  Scenario: AC-01 – Meranie na limite alebo pod limitom nevytvorí upozornenie
    Given CNC-ISEL má limit 4.5 mm/s
    When Prídu nové merania 0.0, 4.0 a 4.5 mm/s
    Then Každé vráti 201, above_limit false a alert null

  @AC-02 @R-02
  Scenario: AC-02 – Tretie prekročenie vytvorí úplné upozornenie
    Given CNC-ISEL má limit 4.5 mm/s
    When Prídu tri nové platné merania s hodnotou 5.0 mm/s
    Then Tretie meranie vráti 201 a upozornenie s konkrétnym meraním, zariadením, časom, hodnotou, limitom, popisom a odporúčaním

  @AC-03 @R-01
  Scenario: AC-03 – Neplatné meranie sa odmietne bez zápisu
    Given CNC-ISEL je nakonfigurované
    When Príde meranie s neplatným ID, zápornou či nekonečnou hodnotou, logickým typom, dátumom mimo kalendára, časom mimo formátu alebo neznámym poľom
    Then Vráti sa 400 invalid_measurement
    And Databáza zostane prázdna

  @AC-04 @R-01
  Scenario: AC-04 – Meranie neznámeho zariadenia sa odmietne
    Given Evidované sú iba dve zariadenia z ukážkovej konfigurácie
    When Príde inak platné meranie pre UNKNOWN
    Then Vráti sa 404 unknown_device a rovnaké ID možno následne použiť pre platné meranie známeho zariadenia

  @AC-05 @R-01
  Scenario: AC-05 – Každé zariadenie má vlastný limit
    Given CNC-ISEL má limit 4.5 a CNC-KONECNY limit 7.0 mm/s
    When Obe zariadenia pošlú po jednom meraní 5.0 mm/s
    Then Iba CNC-ISEL má above_limit true

  @AC-06 @R-03 @NFR-01
  Scenario: AC-06 – Opakovanie po reštarte vráti pôvodný výsledok, zmenený obsah je konflikt
    Given Systém spracoval meranie a následne sa reštartoval
    When Klient pošle pôvodný obsah a potom zmenenú hodnotu pod rovnakým ID
    Then Identické opakovanie vráti 200 s pôvodným výsledkom a zmenená hodnota vráti 409 bez zmeny uloženého výsledku

  @AC-07 @R-03 @NFR-01
  Scenario: AC-07 – Dve súbežné identické požiadavky vytvoria jeden záznam
    Given Meranie ešte nebolo zaznamenané
    When Prídu dve súbežné identické požiadavky
    Then Systém vráti jeden výsledok 201 a jeden 200 s rovnakým telom odpovede

  @AC-08 @R-01 @R-03
  Scenario: AC-08 – HTTP rozhranie vracia pomenované stavy a chyby
    Given HTTP server počúva na loopback
    When Klient pošle platné a opakované meranie, poškodené JSON, príliš veľké telo, nesprávny typ obsahu, neznáme zariadenie alebo konfliktné meranie
    Then C-01 vráti zodpovedajúce HTTP stavy 201, 200, 400, 413, 415, 404 a 409 s JSON odpoveďou

  @AC-09 @NFR-02
  Scenario: AC-09 – Ukážkový server počúva iba na loopback
    Given Inštancia ukážkového HTTP servera je spustená
    When Test zistí jej viazanú adresu
    Then Adresa je 127.0.0.1

  @AC-10 @R-02
  Scenario: AC-10 – Upozornenie rozhoduje poradie prijatia, nie čas merania
    Given CNC-ISEL má limit 4.5 mm/s
    When Prídu štyri nové nadlimitné merania
    And Čas druhého merania je starší než čas prvého
    Then Všetky majú above_limit true a upozornenie vytvorí iba tretie prijaté meranie

  @AC-11 @R-02
  Scenario: AC-11 – Meranie na limite alebo pod limitom ukončí sériu
    Given CNC-ISEL má dve nadlimitné merania
    When Príde meranie presne na limite alebo pod limitom a potom tri nové prekročenia
    Then Upozornenie vznikne až pri treťom prekročení po prerušení

  @AC-12 @R-02
  Scenario: AC-12 – Série zariadení sú oddelené a neovplyvní ich opakovanie ani chyba
    Given Dve zariadenia majú rozpracovanú sériu
    When Požiadavky sa striedajú a medzi nimi prídu opakovanie, konflikt, neplatná požiadavka a neznáme zariadenie
    Then Každé zariadenie vytvorí upozornenie na svojom treťom platnom prekročení

  @AC-13 @R-02 @NFR-01
  Scenario: AC-13 – Séria pretrvá reštart služby
    Given CNC-ISEL má dve prekročenia uložené v databáze
    When Služba sa reštartuje a príde ďalšie prekročenie
    And Klient ho následne zopakuje
    Then Nové meranie vytvorí upozornenie a opakovanie vráti pôvodnú odpoveď bez ďalšieho zápisu

  @AC-14 @R-04 @BS-01
  Scenario: AC-14 – Obsluha posúdi upozornenie raz a posúdenie je dohľadateľné
    Given Tri nové nadlimitné merania vytvorili upozornenie
    When Obsluha potvrdí odchýlku a zapíše zistenia
    Then Upozornenie ukazuje spúšťacie meranie a uložené posúdenie
    And Pokus o druhé posúdenie je konflikt
