from __future__ import annotations

from scrapers.parsers.acopio_parser import AcopioParser
from scrapers.parsers.event_parser import EventParser
from scrapers.parsers.geojson_earthquake import GeoJsonEarthquakeParser
from scrapers.parsers.generic_text_parser import GenericTextParser
from scrapers.parsers.person_parser import PersonParser


PARSERS = {
    "person_parser": PersonParser(),
    "persons": PersonParser(),
    "acopio_parser": AcopioParser(),
    "acopio": AcopioParser(),
    "event_parser": EventParser(),
    "events": EventParser(),
    "geojson_earthquake": GeoJsonEarthquakeParser(),
    "generic_text_parser": GenericTextParser(),
    "text": GenericTextParser(),
    "html": GenericTextParser(),
    "rss": GenericTextParser(),
    "auto": GenericTextParser(),
}


def get_parser(name: str | None):
    parser_name = name or "generic_text_parser"
    return PARSERS.get(parser_name, PARSERS["generic_text_parser"])
