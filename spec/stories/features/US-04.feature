# Kľúčové slová Gherkin sú v angličtine, kroky v slovenčine.
# Prevedené zo spec/scenarios/bs-01.yaml v1.1 a spec/scenarios/pilot.yaml v2.0 bez zmeny významu.
# Stav: proposed. Význam potvrdzuje vlastník požiadavky.
Feature: Výpadok alebo nevierohodné merania (BS-04)

  @AC-18 @R-08 @BS-04
  Scenario: AC-18 – Výpadok merania vytvorí jediný incident až do obnovy
    Given Zariadenie prekročilo interval príjmu meraní
    When Kontrola sa vykoná dvakrát, obsluha incident nahlási, externý servis naplánuje opravu s odstavením a vedúci ju schváli
    And Po verifikácii príde platné meranie
    Then Existuje jediný incident s časom výpadku a obnovy
    And Overenie pred schválením odstavenia je neplatné

  @AC-19 @R-08 @BS-04
  Scenario: AC-19 – Nevierohodná hodnota otvorí incident a nevstúpi do BS-01
    Given Fyzikálne maximum zariadenia je 50 mm/s
    When Príde meranie 51 mm/s
    Then Systém otvorí incident a meranie nevytvorí platné meranie ani upozornenie v BS-01
