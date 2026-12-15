# Kľúčové slová Gherkin sú v angličtine, kroky v slovenčine.
# Prevedené zo spec/scenarios/bs-01.yaml v1.1 a spec/scenarios/pilot.yaml v2.0 bez zmeny významu.
# Stav: proposed. Význam potvrdzuje vlastník požiadavky.
Feature: Vyhodnotenie účinnosti údržby (BS-03)

  @AC-17 @R-07 @BS-03
  Scenario: AC-17 – Hodnotenie uchová ukazovatele za obdobie a filter zariadenia
    Given V období evidujeme potvrdené upozornenie a dve urgentné opravy po 60 minút, jednu bez upozornenia
    When Vedúci uloží hodnotenie pre 200 prevádzkových hodín a schváli ho
    Then Hodnotenie uchová 100 percent potvrdených upozornení, jednu poruchu bez upozornenia a 60 minút odstávky na 100 hodín
    And Filter iného zariadenia nevráti tieto záznamy
