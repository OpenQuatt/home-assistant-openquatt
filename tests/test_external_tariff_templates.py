"""Render the Home Assistant templates with fixture states and clock."""

import datetime as dt
import math
from pathlib import Path
import unittest

try:
    from jinja2 import Environment, StrictUndefined
    import yaml
except ImportError as exc:
    raise unittest.SkipTest("Install requirements-dev.txt to render the HA templates") from exc


PACKAGE = Path(__file__).resolve().parents[1] / "packages" / "external-tariffs.yaml"
EPOCH = 1796472000


def is_number(value):
    try:
        return math.isfinite(float(value))
    except (TypeError, ValueError):
        return False


def as_datetime(value, default):
    try:
        return dt.datetime.fromisoformat(value)
    except (TypeError, ValueError):
        return default


def as_timestamp(value, default=None):
    if value is None:
        return default
    return value.timestamp()


class ExternalTariffTemplatesTest(unittest.TestCase):
    def setUp(self):
        package = yaml.safe_load(PACKAGE.read_text(encoding="utf-8"))
        self.clock = EPOCH
        self.states = {
            "input_text.openquatt_source_electricity_tariff": " sensor.electricity | end ",
            "input_text.openquatt_source_gas_tariff": "sensor.gas|end",
            "sensor.electricity": "-0,085",
            "sensor.gas": "1.29",
        }
        self.attributes = {
            ("sensor.electricity", "end"): EPOCH + 180,
            ("sensor.gas", "end"): EPOCH + 3600,
        }
        env = Environment(undefined=StrictUndefined)
        env.globals.update(
            now=lambda: dt.datetime.fromtimestamp(self.clock, tz=dt.timezone.utc),
            as_timestamp=as_timestamp,
            as_datetime=as_datetime,
            is_number=is_number,
            states=lambda name: self.states.get(name, "unknown"),
            state_attr=lambda name, attr: self.attributes.get((name, attr)),
            has_value=lambda name: self.states.get(name, "unknown") not in {"unknown", "unavailable"},
        )
        self.templates = {
            sensor["unique_id"]: env.from_string(sensor["state"])
            for sensor in package["template"][0]["sensor"]
        }
        self.helpers = package["input_text"]

    def render(self, carrier):
        return self.templates[f"openquatt_{carrier}_tariff"].render().strip()

    def test_exact_firmware_message(self):
        self.assertEqual(self.render("electricity"), f"-0.085000,EUR-kWh,{EPOCH},{EPOCH + 180}")
        self.assertEqual(self.render("gas"), f"1.290000,EUR-m3,{EPOCH},{EPOCH + 900}")
        self.assertEqual(len(self.helpers), 2)

    def test_quote_refresh_caps_deadline_at_real_interval(self):
        self.clock += 60
        self.assertEqual(self.render("electricity"), f"-0.085000,EUR-kWh,{EPOCH + 60},{EPOCH + 180}")
        self.assertEqual(self.render("gas"), f"1.290000,EUR-m3,{EPOCH + 60},{EPOCH + 960}")
        self.clock = EPOCH + 180
        self.assertEqual(self.render("electricity"), "unavailable")

    def test_iso_timestamp_respects_offset(self):
        end = dt.datetime.fromtimestamp(EPOCH + 200, tz=dt.timezone(dt.timedelta(hours=1)))
        self.attributes["sensor.gas", "end"] = end.isoformat()
        self.assertEqual(self.render("gas"), f"1.290000,EUR-m3,{EPOCH},{EPOCH + 200}")
        self.attributes["sensor.gas", "end"] = end.replace(tzinfo=None).isoformat()
        self.assertEqual(self.render("gas"), "unavailable")

    def test_milliseconds_are_not_accepted_as_seconds(self):
        self.attributes["sensor.gas", "end"] = (EPOCH + 180) * 1000
        self.assertEqual(self.render("gas"), "unavailable")

    def test_missing_or_unavailable_data_retracts_instead_of_zero(self):
        for state in ("unknown", "unavailable", "nan", "inf", "tekst"):
            with self.subTest(state=state):
                self.states["sensor.electricity"] = state
                self.assertEqual(self.render("electricity"), "unavailable")
        self.states["sensor.electricity"] = "0"
        self.assertEqual(self.render("electricity"), f"0.000000,EUR-kWh,{EPOCH},{EPOCH + 180}")
        del self.attributes["sensor.electricity", "end"]
        self.assertEqual(self.render("electricity"), "unavailable")

    def test_limits_match_firmware(self):
        for carrier, value in (("electricity", "-10.01"), ("electricity", "10.01"), ("gas", "-0.01"), ("gas", "25.01")):
            with self.subTest(carrier=carrier, value=value):
                self.states[f"sensor.{carrier}"] = value
                self.assertEqual(self.render(carrier), "unavailable")
        self.states["sensor.electricity"] = "-10"
        self.states["sensor.gas"] = "25"
        self.assertTrue(self.render("electricity").startswith("-10.000000,EUR-kWh,"))
        self.assertTrue(self.render("gas").startswith("25.000000,EUR-m3,"))

    def test_unconfigured_and_recursive_sources_are_ignored(self):
        for selector in ("", "sensor.electricity", "sensor.openquatt_gas_tariff|end", "sensor.missing|end"):
            with self.subTest(selector=selector):
                self.states["input_text.openquatt_source_electricity_tariff"] = selector
                self.assertEqual(self.render("electricity"), "unavailable")
        self.assertNotEqual(self.render("gas"), "unavailable")


if __name__ == "__main__":
    unittest.main()
