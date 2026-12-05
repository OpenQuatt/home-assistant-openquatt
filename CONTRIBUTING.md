# Bijdragen

Dashboard- en packagewijzigingen horen in deze repository. Firmware-, ESPHome-
en entity/API-contractwijzigingen horen in
[`OpenQuatt/OpenQuatt`](https://github.com/OpenQuatt/OpenQuatt).

Controleer bij een contractwijziging altijd:

- alle vier dashboardvarianten;
- de optionele packages;
- installatie- en compatibiliteitsdocumentatie;
- of een gekoppelde PR in de andere repository nodig is.

Vermeld in release notes de geteste minimale OpenQuatt- en Home
Assistant-versies. Gebruik geen releaseclaim als die combinatie niet is
gecontroleerd.

## Lokale validatie van de tariefproxies

Installeer in je ontwikkelomgeving `python3 -m pip install -r requirements-dev.txt`
en draai `python3 -m unittest discover -s tests -p 'test_*.py'`. Zonder deze extra
testbibliotheken worden de rendertests overgeslagen en blijft de statische
controle via `python3 scripts/validate.py` beschikbaar.
