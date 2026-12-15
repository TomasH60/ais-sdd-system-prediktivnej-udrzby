# Kľúčové slová Gherkin sú v angličtine, kroky v slovenčine.
# Prevedené zo spec/scenarios/bs-01.yaml v1.1 a spec/scenarios/pilot.yaml v2.0 bez zmeny významu.
# Stav: proposed. Význam potvrdzuje vlastník požiadavky.
Feature: Servisný zásah (BS-02)

  @AC-15 @R-05 @R-06 @BS-02
  Scenario: AC-15 – Potvrdené upozornenie vedie k uzavretému zásahu
    Given Existuje potvrdené upozornenie
    When Obsluha navrhne zásah, vedúci ho schváli, obsluha zapíše výsledok a vedúci potvrdí návrat do výroby
    Then Uzavretý príkaz odkazuje na upozornenie a uchová výsledok, príčinu, odstávku a rozhodnutie

  @AC-16 @R-05 @R-06 @NFR-03 @BS-02
  Scenario: AC-16 – Server odmietne nepovolené kroky zásahu a dovolí opätovné predloženie
    Given Obsluha predložila návrh bez upozornenia
    When Obsluha skúsi schváliť zásah alebo ho začať pred schválením
    And Vedúci návrh odloží s dôvodom a obsluha ho neskôr predloží znova
    Then Zakázané kroky sa odmietnu a upravený návrh sa vráti do stavu na schválenie
