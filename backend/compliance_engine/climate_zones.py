# -*- coding: utf-8 -*-
"""
Canadian Climate Zones for NECB 2020 and ASHRAE 90.1 Compliance

Climate zones are based on Heating Degree Days (HDD) below 18°C
as defined in NECB 2020 and cross-referenced with ASHRAE 90.1 zones.

NECB Climate Zones:
- Zone 4: < 3000 HDD
- Zone 5: 3000 to < 4000 HDD
- Zone 6: 4000 to < 5000 HDD
- Zone 7A: 5000 to < 6000 HDD
- Zone 7B: 6000 to < 7000 HDD
- Zone 8: >= 7000 HDD

Reference: NECB 2020 Table A-1.1.1.1., ASHRAE 90.1-2019 Appendix B
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
from enum import Enum


class NECBZone(str, Enum):
    """NECB 2020 Climate Zones"""
    ZONE_4 = "4"
    ZONE_5 = "5"
    ZONE_6 = "6"
    ZONE_7A = "7A"
    ZONE_7B = "7B"
    ZONE_8 = "8"


class ASHRAEZone(str, Enum):
    """ASHRAE 90.1-2019 Climate Zones (Canadian relevant)"""
    ZONE_4A = "4A"  # Mixed-Humid
    ZONE_5A = "5A"  # Cool-Humid
    ZONE_6A = "6A"  # Cold-Humid
    ZONE_7 = "7"    # Very Cold
    ZONE_8 = "8"    # Subarctic


@dataclass
class ClimateZone:
    """Climate zone data for a location"""
    province: str
    province_code: str
    city: str
    necb_zone: str
    ashrae_zone: str
    hdd_18: int  # Heating Degree Days below 18°C
    cdd_10: int  # Cooling Degree Days above 10°C
    latitude: float
    longitude: float
    winter_design_temp: float  # °C, 1% design condition
    summer_design_temp: float  # °C, 1% design condition
    annual_solar_radiation: float  # kWh/m²/year


# Comprehensive Canadian climate zone database
# Data derived from NECB 2020 Table A-1.1.1.1 and Environment Canada
CANADIAN_CLIMATE_ZONES: Dict[str, List[ClimateZone]] = {
    "BC": [
        ClimateZone("British Columbia", "BC", "Vancouver", "5", "5A", 2926, 44, 49.28, -123.12, -7, 26, 1230),
        ClimateZone("British Columbia", "BC", "Victoria", "5", "5A", 2650, 28, 48.43, -123.37, -5, 24, 1180),
        ClimateZone("British Columbia", "BC", "Kelowna", "5", "5A", 3450, 198, 49.88, -119.49, -16, 33, 1420),
        ClimateZone("British Columbia", "BC", "Prince George", "7A", "7", 5120, 52, 53.92, -122.75, -33, 28, 1150),
        ClimateZone("British Columbia", "BC", "Kamloops", "5", "5A", 3350, 285, 50.67, -120.33, -23, 35, 1380),
        ClimateZone("British Columbia", "BC", "Fort Nelson", "8", "8", 7150, 78, 58.81, -122.70, -42, 28, 1050),
    ],
    "AB": [
        ClimateZone("Alberta", "AB", "Calgary", "6", "6A", 5000, 58, 51.05, -114.07, -29, 29, 1510),
        ClimateZone("Alberta", "AB", "Edmonton", "7A", "7", 5590, 75, 53.55, -113.49, -33, 28, 1440),
        ClimateZone("Alberta", "AB", "Red Deer", "7A", "7", 5420, 48, 52.27, -113.81, -32, 28, 1460),
        ClimateZone("Alberta", "AB", "Lethbridge", "6", "6A", 4510, 145, 49.70, -112.83, -29, 32, 1580),
        ClimateZone("Alberta", "AB", "Grande Prairie", "7B", "7", 6050, 42, 55.17, -118.79, -38, 27, 1280),
        ClimateZone("Alberta", "AB", "Fort McMurray", "7B", "7", 6450, 85, 56.73, -111.38, -40, 29, 1350),
    ],
    "SK": [
        ClimateZone("Saskatchewan", "SK", "Regina", "7A", "7", 5670, 145, 50.45, -104.62, -35, 32, 1580),
        ClimateZone("Saskatchewan", "SK", "Saskatoon", "7A", "7", 5850, 115, 52.13, -106.67, -36, 31, 1540),
        ClimateZone("Saskatchewan", "SK", "Prince Albert", "7B", "7", 6280, 85, 53.20, -105.75, -39, 29, 1420),
        ClimateZone("Saskatchewan", "SK", "Swift Current", "6", "6A", 4950, 165, 50.28, -107.80, -32, 33, 1620),
    ],
    "MB": [
        ClimateZone("Manitoba", "MB", "Winnipeg", "7A", "7", 5780, 185, 49.90, -97.14, -33, 31, 1510),
        ClimateZone("Manitoba", "MB", "Brandon", "7A", "7", 5920, 145, 49.85, -99.95, -34, 31, 1490),
        ClimateZone("Manitoba", "MB", "Thompson", "8", "8", 7680, 65, 55.74, -97.86, -43, 26, 1280),
        ClimateZone("Manitoba", "MB", "Churchill", "8", "8", 8950, 12, 58.77, -94.17, -40, 18, 1150),
    ],
    "ON": [
        ClimateZone("Ontario", "ON", "Toronto", "5", "5A", 3520, 285, 43.65, -79.38, -18, 31, 1380),
        ClimateZone("Ontario", "ON", "Ottawa", "6", "6A", 4440, 215, 45.42, -75.70, -25, 30, 1350),
        ClimateZone("Ontario", "ON", "Hamilton", "5", "5A", 3680, 245, 43.25, -79.85, -17, 30, 1360),
        ClimateZone("Ontario", "ON", "London", "5", "5A", 3850, 215, 42.98, -81.25, -19, 30, 1340),
        ClimateZone("Ontario", "ON", "Windsor", "5", "5A", 3420, 385, 42.30, -83.03, -16, 32, 1420),
        ClimateZone("Ontario", "ON", "Thunder Bay", "7A", "7", 5580, 85, 48.38, -89.25, -31, 27, 1320),
        ClimateZone("Ontario", "ON", "Sudbury", "6", "6A", 4850, 125, 46.49, -81.01, -28, 28, 1290),
        ClimateZone("Ontario", "ON", "Kingston", "6", "6A", 4120, 195, 44.23, -76.49, -22, 29, 1360),
        ClimateZone("Ontario", "ON", "Timmins", "7A", "7", 5850, 75, 48.47, -81.33, -34, 27, 1250),
        ClimateZone("Ontario", "ON", "Kenora", "7A", "7", 5720, 95, 49.77, -94.49, -33, 28, 1340),
    ],
    "QC": [
        ClimateZone("Quebec", "QC", "Montreal", "6", "6A", 4280, 235, 45.50, -73.57, -23, 30, 1350),
        ClimateZone("Quebec", "QC", "Quebec City", "6", "6A", 4850, 145, 46.81, -71.21, -26, 28, 1280),
        ClimateZone("Quebec", "QC", "Sherbrooke", "6", "6A", 4680, 145, 45.40, -71.89, -26, 28, 1300),
        ClimateZone("Quebec", "QC", "Trois-Rivieres", "6", "6A", 4520, 175, 46.35, -72.55, -25, 29, 1310),
        ClimateZone("Quebec", "QC", "Chicoutimi", "7A", "7", 5480, 95, 48.43, -71.07, -30, 27, 1220),
        ClimateZone("Quebec", "QC", "Sept-Iles", "7A", "7", 5680, 35, 50.22, -66.38, -28, 24, 1180),
        ClimateZone("Quebec", "QC", "Rouyn-Noranda", "7A", "7", 5820, 85, 48.24, -79.02, -33, 27, 1280),
        ClimateZone("Quebec", "QC", "Kuujjuaq", "8", "8", 8250, 8, 58.10, -68.42, -38, 18, 1020),
    ],
    "NB": [
        ClimateZone("New Brunswick", "NB", "Saint John", "6", "6A", 4380, 85, 45.27, -66.06, -22, 25, 1250),
        ClimateZone("New Brunswick", "NB", "Fredericton", "6", "6A", 4520, 125, 45.95, -66.64, -25, 28, 1280),
        ClimateZone("New Brunswick", "NB", "Moncton", "6", "6A", 4480, 105, 46.09, -64.78, -23, 27, 1270),
        ClimateZone("New Brunswick", "NB", "Bathurst", "6", "6A", 4650, 85, 47.62, -65.65, -24, 26, 1240),
    ],
    "NS": [
        ClimateZone("Nova Scotia", "NS", "Halifax", "6", "6A", 4100, 85, 44.65, -63.57, -18, 26, 1280),
        ClimateZone("Nova Scotia", "NS", "Sydney", "6", "6A", 4350, 55, 46.14, -60.19, -18, 24, 1220),
        ClimateZone("Nova Scotia", "NS", "Yarmouth", "5", "5A", 3650, 42, 43.83, -66.12, -14, 23, 1240),
        ClimateZone("Nova Scotia", "NS", "Truro", "6", "6A", 4280, 85, 45.37, -63.27, -20, 26, 1260),
    ],
    "PE": [
        ClimateZone("Prince Edward Island", "PE", "Charlottetown", "6", "6A", 4480, 85, 46.24, -63.13, -20, 25, 1260),
        ClimateZone("Prince Edward Island", "PE", "Summerside", "6", "6A", 4420, 75, 46.40, -63.79, -19, 25, 1250),
    ],
    "NL": [
        ClimateZone("Newfoundland and Labrador", "NL", "St. John's", "6", "6A", 4650, 22, 47.57, -52.71, -16, 22, 1180),
        ClimateZone("Newfoundland and Labrador", "NL", "Corner Brook", "6", "6A", 4450, 48, 48.95, -57.95, -20, 24, 1200),
        ClimateZone("Newfoundland and Labrador", "NL", "Gander", "6", "6A", 4820, 42, 48.95, -54.57, -22, 23, 1190),
        ClimateZone("Newfoundland and Labrador", "NL", "Happy Valley-Goose Bay", "7B", "7", 6280, 55, 53.32, -60.42, -32, 25, 1120),
        ClimateZone("Newfoundland and Labrador", "NL", "Labrador City", "8", "8", 7150, 42, 52.94, -66.92, -38, 24, 1080),
    ],
    "YT": [
        ClimateZone("Yukon", "YT", "Whitehorse", "7B", "7", 6580, 55, 60.72, -135.05, -40, 25, 1180),
        ClimateZone("Yukon", "YT", "Dawson City", "8", "8", 7850, 65, 64.06, -139.43, -48, 26, 1080),
    ],
    "NT": [
        ClimateZone("Northwest Territories", "NT", "Yellowknife", "8", "8", 8170, 85, 62.45, -114.37, -42, 25, 1250),
        ClimateZone("Northwest Territories", "NT", "Inuvik", "8", "8", 9650, 28, 68.36, -133.72, -44, 22, 980),
        ClimateZone("Northwest Territories", "NT", "Hay River", "8", "8", 7250, 95, 60.82, -115.73, -40, 26, 1220),
    ],
    "NU": [
        ClimateZone("Nunavut", "NU", "Iqaluit", "8", "8", 9480, 2, 63.75, -68.52, -40, 15, 980),
        ClimateZone("Nunavut", "NU", "Rankin Inlet", "8", "8", 10250, 5, 62.82, -92.09, -42, 14, 920),
        ClimateZone("Nunavut", "NU", "Cambridge Bay", "8", "8", 10850, 2, 69.12, -105.05, -44, 12, 880),
        ClimateZone("Nunavut", "NU", "Resolute Bay", "8", "8", 12250, 0, 74.72, -94.97, -45, 8, 850),
    ],
}


def get_climate_zone_for_province(province_code: str, city: Optional[str] = None) -> ClimateZone:
    """
    Get climate zone data for a province and optionally a specific city.

    Args:
        province_code: Two-letter province code (e.g., "ON", "BC", "AB")
        city: Optional city name for more specific data

    Returns:
        ClimateZone data for the location

    Raises:
        ValueError: If province not found
    """
    zones = CANADIAN_CLIMATE_ZONES.get(province_code.upper())
    if not zones:
        raise ValueError(f"Province code '{province_code}' not found")

    if city:
        for zone in zones:
            if zone.city.lower() == city.lower():
                return zone
        # If city not found, return first (typically largest city)

    return zones[0]


def get_all_cities_for_province(province_code: str) -> List[str]:
    """Get list of all cities with climate data for a province."""
    zones = CANADIAN_CLIMATE_ZONES.get(province_code.upper(), [])
    return [zone.city for zone in zones]


def get_heating_degree_days(province_code: str, city: Optional[str] = None) -> int:
    """Get heating degree days for a location."""
    zone = get_climate_zone_for_province(province_code, city)
    return zone.hdd_18


def get_design_temperatures(province_code: str, city: Optional[str] = None) -> Tuple[float, float]:
    """Get winter and summer design temperatures for a location."""
    zone = get_climate_zone_for_province(province_code, city)
    return zone.winter_design_temp, zone.summer_design_temp


def necb_zone_from_hdd(hdd: int) -> str:
    """Determine NECB climate zone from heating degree days."""
    if hdd < 3000:
        return "4"
    elif hdd < 4000:
        return "5"
    elif hdd < 5000:
        return "6"
    elif hdd < 6000:
        return "7A"
    elif hdd < 7000:
        return "7B"
    else:
        return "8"


def get_all_provinces() -> List[Dict]:
    """Get list of all Canadian provinces with codes."""
    provinces = []
    for code, zones in CANADIAN_CLIMATE_ZONES.items():
        if zones:
            provinces.append({
                "code": code,
                "name": zones[0].province,
                "cities": [z.city for z in zones],
                "climate_zones": list(set(z.necb_zone for z in zones)),
            })
    return sorted(provinces, key=lambda x: x["name"])
