# Kľúčové slová Gherkin sú v angličtine, kroky v slovenčine.
# Prevedené zo spec/scenarios/bs-01.yaml v1.1 a spec/scenarios/pilot.yaml v2.0 bez zmeny významu.
# Stav: proposed. Význam potvrdzuje vlastník požiadavky.
Feature: Spoločné rozhranie pilotu a kontrola rolí (BS-01 až BS-05)

  @AC-22 @NFR-03 @NFR-04 @BS-01 @BS-02 @BS-03 @BS-04 @BS-05
  Scenario: AC-22 – Rozhranie sprístupní päť scenárov a odmietne nesprávnu rolu
    Given Lokálny server v2.0 počúva na 127.0.0.1
    When Klient otvorí webový vstup, zdroje, stav a skúsi vykonať pracovný zápis pod nesprávnou rolou
    Then Server sprístupní rozhranie s piatimi položkami navigácie a stav
    And Zápis pre neoprávnenú rolu vráti HTTP 403
