# -*- coding: utf-8 -*-
"""
NECB 2020 (National Energy Code of Canada for Buildings) Requirements

This module contains prescriptive requirements from NECB 2020 including:
- Building envelope requirements (Table 3.2.2.2)
- Lighting power density allowances (Table 4.2.1.6)
- HVAC system requirements (Division 5)
- Service water heating (Division 6)

Reference: National Research Council Canada, NECB 2020
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
from enum import Enum


class BuildingType(str, Enum):
    """NECB Building Types for compliance checking"""
    OFFICE = "office"
    RETAIL = "retail"
    SCHOOL = "school"
    WAREHOUSE = "warehouse"
    HEALTHCARE = "healthcare"
    HOTEL = "hotel"
    RESTAURANT = "restaurant"
    MULTIFAMILY = "multifamily"
    ASSEMBLY = "assembly"
    MANUFACTURING = "manufacturing"


@dataclass
class EnvelopeRequirements:
    """NECB 2020 Building Envelope Requirements (Table 3.2.2.2)"""
    climate_zone: str
    # Overall thermal transmittance (U-value) in W/(m²·K)
    wall_u_value: float  # Above-grade walls
    roof_u_value: float  # Roofs
    floor_u_value: float  # Floors over unheated spaces
    slab_r_value: float  # Slab-on-grade R-value (m²·K/W)
    # Fenestration
    window_u_value: float  # Windows and glazed doors
    skylight_u_value: float  # Skylights
    door_u_value: float  # Opaque doors
    # Solar Heat Gain Coefficient
    window_shgc_max: float  # Maximum SHGC for windows
    skylight_shgc_max: float  # Maximum SHGC for skylights
    # Fenestration limits
    max_fdwr: float  # Maximum fenestration-to-wall ratio (%)
    max_srr: float  # Maximum skylight-to-roof ratio (%)


@dataclass
class LightingRequirements:
    """NECB 2020 Lighting Power Density Requirements (Table 4.2.1.6)"""
    space_type: str
    lpd_w_per_m2: float  # Lighting Power Density (W/m²)
    description: str


@dataclass
class HVACRequirements:
    """NECB 2020 HVAC System Requirements (Division 5)"""
    climate_zone: str
    # Economizer requirements
    economizer_required_capacity_kw: float  # Minimum cooling capacity for economizer
    # Energy recovery requirements
    energy_recovery_required_cfm: float  # Minimum outdoor air for ERV
    energy_recovery_effectiveness: float  # Minimum effectiveness (%)
    # Equipment efficiency
    min_boiler_efficiency: float  # Minimum thermal efficiency (%)
    min_furnace_efficiency: float  # Minimum AFUE (%)
    min_chiller_cop: float  # Minimum COP at full load
    min_heat_pump_cop: float  # Minimum heating COP
    min_heat_pump_eer: float  # Minimum cooling EER
    # Temperature setbacks
    setback_required: bool
    min_setback_heating: float  # Minimum setback from heating setpoint (°C)
    min_setup_cooling: float  # Minimum setup from cooling setpoint (°C)


@dataclass
class NECB2020Requirements:
    """Complete NECB 2020 Requirements Package"""
    climate_zone: str
    envelope: EnvelopeRequirements
    hvac: HVACRequirements
    lighting_lpd: Dict[str, float]
    service_water: Dict[str, float]


# NECB 2020 Envelope Requirements by Climate Zone (Table 3.2.2.2)
ENVELOPE_REQUIREMENTS: Dict[str, EnvelopeRequirements] = {
    "4": EnvelopeRequirements(
        climate_zone="4",
        wall_u_value=0.315,
        roof_u_value=0.183,
        floor_u_value=0.227,
        slab_r_value=1.0,
        window_u_value=2.20,
        skylight_u_value=3.35,
        door_u_value=2.20,
        window_shgc_max=0.40,
        skylight_shgc_max=0.40,
        max_fdwr=40.0,
        max_srr=5.0,
    ),
    "5": EnvelopeRequirements(
        climate_zone="5",
        wall_u_value=0.278,
        roof_u_value=0.164,
        floor_u_value=0.210,
        slab_r_value=1.32,
        window_u_value=2.00,
        skylight_u_value=3.00,
        door_u_value=2.00,
        window_shgc_max=0.40,
        skylight_shgc_max=0.40,
        max_fdwr=40.0,
        max_srr=5.0,
    ),
    "6": EnvelopeRequirements(
        climate_zone="6",
        wall_u_value=0.247,
        roof_u_value=0.156,
        floor_u_value=0.197,
        slab_r_value=1.76,
        window_u_value=1.80,
        skylight_u_value=2.70,
        door_u_value=1.80,
        window_shgc_max=0.40,
        skylight_shgc_max=0.40,
        max_fdwr=40.0,
        max_srr=5.0,
    ),
    "7A": EnvelopeRequirements(
        climate_zone="7A",
        wall_u_value=0.210,
        roof_u_value=0.138,
        floor_u_value=0.183,
        slab_r_value=2.20,
        window_u_value=1.60,
        skylight_u_value=2.40,
        door_u_value=1.60,
        window_shgc_max=0.40,
        skylight_shgc_max=0.40,
        max_fdwr=40.0,
        max_srr=5.0,
    ),
    "7B": EnvelopeRequirements(
        climate_zone="7B",
        wall_u_value=0.183,
        roof_u_value=0.121,
        floor_u_value=0.162,
        slab_r_value=2.64,
        window_u_value=1.40,
        skylight_u_value=2.10,
        door_u_value=1.40,
        window_shgc_max=0.40,
        skylight_shgc_max=0.40,
        max_fdwr=40.0,
        max_srr=5.0,
    ),
    "8": EnvelopeRequirements(
        climate_zone="8",
        wall_u_value=0.156,
        roof_u_value=0.110,
        floor_u_value=0.151,
        slab_r_value=3.52,
        window_u_value=1.20,
        skylight_u_value=1.80,
        door_u_value=1.20,
        window_shgc_max=0.40,
        skylight_shgc_max=0.35,
        max_fdwr=40.0,
        max_srr=5.0,
    ),
}


# NECB 2020 Lighting Power Density by Space Type (Table 4.2.1.6)
LIGHTING_LPD: Dict[str, LightingRequirements] = {
    "office_enclosed": LightingRequirements("office_enclosed", 9.7, "Enclosed Office"),
    "office_open": LightingRequirements("office_open", 8.8, "Open Plan Office"),
    "conference": LightingRequirements("conference", 11.8, "Conference/Meeting Room"),
    "lobby": LightingRequirements("lobby", 11.5, "Lobby"),
    "corridor": LightingRequirements("corridor", 6.6, "Corridor/Transition"),
    "stairway": LightingRequirements("stairway", 5.9, "Stairway"),
    "restroom": LightingRequirements("restroom", 9.7, "Restroom"),
    "electrical_mechanical": LightingRequirements("electrical_mechanical", 12.9, "Electrical/Mechanical Room"),
    "classroom": LightingRequirements("classroom", 12.9, "Classroom/Lecture Hall"),
    "laboratory": LightingRequirements("laboratory", 15.1, "Laboratory"),
    "library_reading": LightingRequirements("library_reading", 11.8, "Library Reading Area"),
    "library_stacks": LightingRequirements("library_stacks", 16.1, "Library Stacks"),
    "retail_sales": LightingRequirements("retail_sales", 15.1, "Retail Sales Area"),
    "retail_mall": LightingRequirements("retail_mall", 12.9, "Mall Concourse"),
    "dining": LightingRequirements("dining", 7.5, "Dining Area"),
    "food_prep": LightingRequirements("food_prep", 11.8, "Food Preparation"),
    "hotel_guest": LightingRequirements("hotel_guest", 10.8, "Hotel Guest Room"),
    "hotel_lobby": LightingRequirements("hotel_lobby", 10.8, "Hotel Lobby"),
    "hospital_patient": LightingRequirements("hospital_patient", 6.5, "Hospital Patient Room"),
    "hospital_exam": LightingRequirements("hospital_exam", 14.0, "Hospital Exam/Treatment"),
    "hospital_nurse": LightingRequirements("hospital_nurse", 9.7, "Hospital Nurse Station"),
    "hospital_operating": LightingRequirements("hospital_operating", 22.6, "Operating Room"),
    "warehouse_fine": LightingRequirements("warehouse_fine", 12.9, "Warehouse - Fine Storage"),
    "warehouse_bulk": LightingRequirements("warehouse_bulk", 6.5, "Warehouse - Bulk Storage"),
    "manufacturing": LightingRequirements("manufacturing", 12.9, "Manufacturing"),
    "gymnasium": LightingRequirements("gymnasium", 9.7, "Gymnasium"),
    "parking_garage": LightingRequirements("parking_garage", 2.2, "Parking Garage"),
}


# NECB 2020 HVAC Requirements by Climate Zone
HVAC_REQUIREMENTS: Dict[str, HVACRequirements] = {
    "4": HVACRequirements(
        climate_zone="4",
        economizer_required_capacity_kw=20.0,
        energy_recovery_required_cfm=1000,
        energy_recovery_effectiveness=50.0,
        min_boiler_efficiency=84.0,
        min_furnace_efficiency=90.0,
        min_chiller_cop=5.5,
        min_heat_pump_cop=3.3,
        min_heat_pump_eer=11.0,
        setback_required=True,
        min_setback_heating=3.0,
        min_setup_cooling=3.0,
    ),
    "5": HVACRequirements(
        climate_zone="5",
        economizer_required_capacity_kw=20.0,
        energy_recovery_required_cfm=1000,
        energy_recovery_effectiveness=50.0,
        min_boiler_efficiency=85.0,
        min_furnace_efficiency=92.0,
        min_chiller_cop=5.5,
        min_heat_pump_cop=3.4,
        min_heat_pump_eer=11.0,
        setback_required=True,
        min_setback_heating=3.0,
        min_setup_cooling=3.0,
    ),
    "6": HVACRequirements(
        climate_zone="6",
        economizer_required_capacity_kw=20.0,
        energy_recovery_required_cfm=750,
        energy_recovery_effectiveness=55.0,
        min_boiler_efficiency=86.0,
        min_furnace_efficiency=94.0,
        min_chiller_cop=5.5,
        min_heat_pump_cop=3.4,
        min_heat_pump_eer=11.0,
        setback_required=True,
        min_setback_heating=4.0,
        min_setup_cooling=3.0,
    ),
    "7A": HVACRequirements(
        climate_zone="7A",
        economizer_required_capacity_kw=18.0,
        energy_recovery_required_cfm=500,
        energy_recovery_effectiveness=60.0,
        min_boiler_efficiency=88.0,
        min_furnace_efficiency=95.0,
        min_chiller_cop=5.5,
        min_heat_pump_cop=3.5,
        min_heat_pump_eer=11.5,
        setback_required=True,
        min_setback_heating=5.0,
        min_setup_cooling=3.0,
    ),
    "7B": HVACRequirements(
        climate_zone="7B",
        economizer_required_capacity_kw=18.0,
        energy_recovery_required_cfm=500,
        energy_recovery_effectiveness=65.0,
        min_boiler_efficiency=90.0,
        min_furnace_efficiency=95.0,
        min_chiller_cop=5.5,
        min_heat_pump_cop=3.5,
        min_heat_pump_eer=11.5,
        setback_required=True,
        min_setback_heating=5.0,
        min_setup_cooling=3.0,
    ),
    "8": HVACRequirements(
        climate_zone="8",
        economizer_required_capacity_kw=15.0,
        energy_recovery_required_cfm=300,
        energy_recovery_effectiveness=70.0,
        min_boiler_efficiency=92.0,
        min_furnace_efficiency=96.0,
        min_chiller_cop=5.5,
        min_heat_pump_cop=3.6,
        min_heat_pump_eer=12.0,
        setback_required=True,
        min_setback_heating=6.0,
        min_setup_cooling=3.0,
    ),
}


# Service Water Heating Efficiency Requirements (Table 6.2.2.1)
SERVICE_WATER_HEATING: Dict[str, Dict[str, float]] = {
    "gas_storage": {
        "small": 0.80,  # <= 75,000 Btu/h
        "large": 0.82,  # > 75,000 Btu/h
    },
    "gas_instantaneous": {
        "small": 0.82,
        "large": 0.85,
    },
    "electric_storage": {
        "all": 0.95,  # Standby loss limit
    },
    "heat_pump_water_heater": {
        "all": 2.0,  # Minimum COP
    },
}


def get_necb_envelope_requirements(climate_zone: str) -> EnvelopeRequirements:
    """
    Get NECB 2020 envelope requirements for a climate zone.

    Args:
        climate_zone: NECB climate zone (4, 5, 6, 7A, 7B, or 8)

    Returns:
        EnvelopeRequirements dataclass

    Raises:
        ValueError: If climate zone not recognized
    """
    req = ENVELOPE_REQUIREMENTS.get(climate_zone)
    if not req:
        raise ValueError(f"Climate zone '{climate_zone}' not found in NECB 2020")
    return req


def get_necb_lighting_requirements(space_type: str) -> LightingRequirements:
    """
    Get NECB 2020 lighting power density requirement for a space type.

    Args:
        space_type: Space type key (e.g., "office_enclosed", "retail_sales")

    Returns:
        LightingRequirements dataclass

    Raises:
        ValueError: If space type not recognized
    """
    req = LIGHTING_LPD.get(space_type.lower())
    if not req:
        # Return generic office value if not found
        return LIGHTING_LPD.get("office_enclosed")
    return req


def get_necb_hvac_requirements(climate_zone: str) -> HVACRequirements:
    """
    Get NECB 2020 HVAC requirements for a climate zone.

    Args:
        climate_zone: NECB climate zone (4, 5, 6, 7A, 7B, or 8)

    Returns:
        HVACRequirements dataclass

    Raises:
        ValueError: If climate zone not recognized
    """
    req = HVAC_REQUIREMENTS.get(climate_zone)
    if not req:
        raise ValueError(f"Climate zone '{climate_zone}' not found in NECB 2020")
    return req


def get_all_lighting_requirements() -> Dict[str, LightingRequirements]:
    """Get all lighting power density requirements."""
    return LIGHTING_LPD.copy()


def check_envelope_compliance(
    climate_zone: str,
    wall_u: float,
    roof_u: float,
    window_u: float,
    window_shgc: float,
    fdwr: float,
) -> Dict[str, Dict[str, any]]:
    """
    Check building envelope against NECB 2020 requirements.

    Returns dict with compliance status for each parameter.
    """
    req = get_necb_envelope_requirements(climate_zone)

    results = {
        "wall": {
            "value": wall_u,
            "requirement": req.wall_u_value,
            "compliant": wall_u <= req.wall_u_value,
            "margin": req.wall_u_value - wall_u,
        },
        "roof": {
            "value": roof_u,
            "requirement": req.roof_u_value,
            "compliant": roof_u <= req.roof_u_value,
            "margin": req.roof_u_value - roof_u,
        },
        "window": {
            "value": window_u,
            "requirement": req.window_u_value,
            "compliant": window_u <= req.window_u_value,
            "margin": req.window_u_value - window_u,
        },
        "window_shgc": {
            "value": window_shgc,
            "requirement": req.window_shgc_max,
            "compliant": window_shgc <= req.window_shgc_max,
            "margin": req.window_shgc_max - window_shgc,
        },
        "fdwr": {
            "value": fdwr,
            "requirement": req.max_fdwr,
            "compliant": fdwr <= req.max_fdwr,
            "margin": req.max_fdwr - fdwr,
        },
    }

    return results


def check_lighting_compliance(
    space_type: str,
    installed_lpd: float,
) -> Dict[str, any]:
    """
    Check lighting power density against NECB 2020 requirements.

    Returns dict with compliance status.
    """
    req = get_necb_lighting_requirements(space_type)

    return {
        "space_type": space_type,
        "installed_lpd": installed_lpd,
        "allowed_lpd": req.lpd_w_per_m2,
        "compliant": installed_lpd <= req.lpd_w_per_m2,
        "margin": req.lpd_w_per_m2 - installed_lpd,
        "percent_of_allowed": (installed_lpd / req.lpd_w_per_m2) * 100,
    }
