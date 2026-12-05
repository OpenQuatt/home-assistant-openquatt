# Stroom- en gasprijzen uit Home Assistant

Gebruik [external-tariffs.yaml](../packages/external-tariffs.yaml) om aan
OpenQuatt een stroomprijs en/of gasprijs uit je eigen Home Assistant te
leveren. Het package is optioneel en staat los van de dashboards en het
package voor dynamische bronnen. Je hebt firmware nodig die bij **Tarieven
en kosten** de bron **Home Assistant** aanbiedt. De gewone ESPHome-koppeling
moet werken en de klok van de controller moet gesynchroniseerd zijn.

## Installatie

1. Zet [packages aan](installation.md#optioneel-dynamische-bronselectie-via-home-assistant)
   en zet het bestand in `/config/packages/openquatt_external_tariffs.yaml`.
2. Herstart Home Assistant om zowel de helpers als de templates te laden.
3. Vul een of beide helpers in via **Instellingen → Apparaten en diensten →
   Helpers**. Laat een helper leeg als je die prijs niet wilt leveren.
4. Kies in OpenQuatt bij **Tarieven en kosten** voor iedere gewenste
   energiedrager de bron **Home Assistant**.

| Helper | Voorbeeldwaarde | Uitvoer voor OpenQuatt |
| --- | --- | --- |
| `input_text.openquatt_source_electricity_tariff` | `sensor.mijn_all_in_stroomprijs\|valid_until` | `sensor.openquatt_electricity_tariff` |
| `input_text.openquatt_source_gas_tariff` | `sensor.mijn_all_in_gasprijs\|valid_until` | `sensor.openquatt_gas_tariff` |

De helperwaarde bestaat uit **entity-ID**, een verticale streep en de naam
van het **attribuut met de eindtijd**. De voorbeelden zijn geen ingebouwde
entiteiten. Kijk bij **Ontwikkelaarshulpmiddelen → Statussen** welke
entiteit en attributen je eigen bron biedt.

## Wat moet de bron leveren?

- De status van de entiteit is de variabele **all-in afnameprijs**,
  inclusief variabele opslag, energiebelasting en btw. Gebruik euro per
  kWh voor stroom of euro per m³ voor gas. Gebruik geen centen, vaste
  maandbedragen of terugleverprijzen. Dit package rekent niets om en
  voegt geen toeslagen toe. Negatieve stroomprijzen en een echte nulprijs
  zijn toegestaan; negatieve gasprijzen niet.
- Het genoemde attribuut is de werkelijke eindtijd van **diezelfde
  prijs**: Unix-seconden of een datum en tijd mét tijdzone, bijvoorbeeld
  `2026-12-05T13:15:00+01:00`. Geeft je bron prijs en eindtijd apart,
  maak dan eerst één eigen template-entiteit die beide uit hetzelfde
  prijsinterval haalt. Verzin geen eindtijd op basis van `now()` als de
  prijsbron zelf niet meer bijwerkt: daarmee kan een oude prijs geldig lijken.

## Bij uitval

Home Assistant verstuurt het samengestelde prijsbericht bij veranderingen en
ververst het ongeveer elke minuut zolang de bron geldig is. De geldigheidsduur
loopt nooit verder dan het einde van het broninterval of 15 minuten na
verzending. Een onbekende, onbeschikbare, ongeldige of verlopen bron levert
`unavailable` op. OpenQuatt trekt het tarief dan in; bij een verbroken
verbinding verstrijkt het bestaande bericht vanzelf. De algemene HA-heartbeat
verlengt deze prijs niet. Controleer de twee uitvoerentiteiten in
**Ontwikkelaarshulpmiddelen → Statussen**; hernoem hun entity-ID niet.
