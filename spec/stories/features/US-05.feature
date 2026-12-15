# Kľúčové slová Gherkin sú v angličtine, kroky v slovenčine.
# Prevedené zo spec/scenarios/bs-01.yaml v1.1 a spec/scenarios/pilot.yaml v2.0 bez zmeny významu.
# Stav: proposed. Význam potvrdzuje vlastník požiadavky.
Feature: Riadená konfigurácia monitorovania (BS-05)

  @AC-20 @R-07 @R-09 @NFR-03 @BS-05
  Scenario: AC-20 – Aktivovaný limit platí po reštarte a je auditovaný
    Given Vedúci schválil hodnotenie odporúčajúce zvýšenie limitu zo 4.5 na 6.0 mm/s
    When Návrh prejde skúškou, zaškolením, aktiváciou a reštartom
    Then Hodnota 5.0 mm/s je v novom limite
    And Audit obsahuje autora, čas, dôvod, pôvodnú hodnotu a novú hodnotu

  @AC-21 @R-09 @BS-05
  Scenario: AC-21 – Nové zariadenie prijíma merania až po aktivácii
    Given Existuje návrh na zaradenie zariadenia LIS-01
    When Meranie sa odošle pred aktiváciou a neskôr po schválení, skúške, zaškolení a aktivácii
    Then Prevádzkové meranie sa prijme až po aktivácii
