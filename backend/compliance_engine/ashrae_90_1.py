# -*- coding: utf-8 -*-
"""
ASHRAE 90.1-2019 Requirements for Building Energy Compliance

This module contains prescriptive requirements from ASHRAE 90.1-2019 including:
- Building envelope requirements (Table 5.5)
- Lighting power density allowances (Table 9.6.1)
- HVAC system requirements (Section 6)
- Energy cost budget method reference data

Reference: ASHRAE Standard 90.1-2019, Energy Standard for Buildings Except Low-Rise Residential Buildings
"""

from dataclasses import dataclass
from typing import Dict, List, Optional
from enum import Enum


class ASHRAEClimateZone(str, Enum):
    """ASHRAE Climate Zones (Canadian-relevant)"""
    ZONE_4A = "4A"
    ZONE_5A = "5A"
    ZONE_6A = "6A"
    ZONE_7 = "7"
    ZONE_8 = "8"


@dataclass
class EnvelopeRequirements:
    """ASHRAE 90.1-2019 Building Envelope Requirements (Table 5.5)"""
    climate_zone: str
    # Assembly U-factors in W/(m²·K)
    # Nonresidential
    wall_mass_u: float  # Mass walls
    wall_metal_u: float  # Metal building walls
    wall_steel_u: float  # Steel-framed walls
    wall_wood_u: float  # Wood-framed walls
    roof_insulation_above_u: float  # Insulation entirely above deck
    roof_metal_u: float  # Metal building roof
    roof_attic_u: float  # Attic roof
    floor_mass_u: float  # Mass floor
    floor_steel_u: float  # Steel-framed floor
    floor_wood_u: float  # Wood-framed floor
    slab_unheated_r: float  # Unheated slab R-value (m²·K/W)
    slab_heated_r: float  # Heated slab R-value
    # Fenestration
    window_u_fixed: float  # Fixed window
    window_u_operable: float  # Operable window
    window_shgc: float  # Maximum SHGC (N, NE, NW)
    window_shgc_all: float  # Maximum SHGC (all orientations)
    skylight_u: float  # Skylight with curb
    skylight_shgc: float  # Maximum SHGC
    door_u_swinging: float  # Swinging door
    door_u_nonswinging: float  # Non-swinging door


@dataclass
class LightingRequirements:
    """ASHRAE 90.1-2019 Lighting Power Density (Table 9.6.1)"""
    space_type: str
    lpd_w_per_m2: float  # Building Area Method LPD
    lpd_w_per_ft2: float  # Original imperial value
    description: str


@dataclass
class HVACEfficiencyRequirements:
    """ASHRAE 90.1-2019 HVAC Minimum Efficiency Requirements"""
    equipment_type: str
    size_category: str
    path_a_efficiency: float  # Path A (typically EER/IEER)
    path_b_efficiency: float  # Path B (typically SEER/HSPF)
    efficiency_metric: str  # EER, COP, AFUE, etc.
    notes: str


@dataclass
class ASHRAE901Requirements:
    """Complete ASHRAE 90.1-2019 Requirements Package"""
    climate_zone: str
    envelope: EnvelopeRequirements
    lighting_lpd: Dict[str, float]
    hvac: Dict[str, HVACEfficiencyRequirements]


# ASHRAE 90.1-2019 Envelope Requirements by Climate Zone (Table 5.5)
# Values converted to SI units (W/(m²·K) and m²·K/W)
ENVELOPE_REQUIREMENTS: Dict[str, EnvelopeRequirements] = {
    "4A": EnvelopeRequirements(
        climate_zone="4A",
        wall_mass_u=0.580,
        wall_metal_u=0.420,
        wall_steel_u=0.365,
        wall_wood_u=0.365,
        roof_insulation_above_u=0.184,
        roof_metal_u=0.227,
        roof_attic_u=0.153,
        floor_mass_u=0.363,
        floor_steel_u=0.227,
        floor_wood_u=0.227,
        slab_unheated_r=0.0,  # NR
        slab_heated_r=1.76,
        window_u_fixed=2.27,
        window_u_operable=2.27,
        window_shgc=0.40,
        window_shgc_all=0.40,
        skylight_u=3.41,
        skylight_shgc=0.40,
        door_u_swinging=2.84,
        door_u_nonswinging=2.84,
    ),
    "5A": EnvelopeRequirements(
        climate_zone="5A",
        wall_mass_u=0.513,
        wall_metal_u=0.352,
        wall_steel_u=0.315,
        wall_wood_u=0.291,
        roof_insulation_above_u=0.153,
        roof_metal_u=0.193,
        roof_attic_u=0.136,
        floor_mass_u=0.322,
        floor_steel_u=0.227,
        floor_wood_u=0.193,
        slab_unheated_r=0.0,  # NR
        slab_heated_r=1.76,
        window_u_fixed=2.04,
        window_u_operable=2.04,
        window_shgc=0.40,
        window_shgc_all=0.40,
        skylight_u=3.12,
        skylight_shgc=0.40,
        door_u_swinging=2.84,
        door_u_nonswinging=2.84,
    ),
    "6A": EnvelopeRequirements(
        climate_zone="6A",
        wall_mass_u=0.453,
        wall_metal_u=0.318,
        wall_steel_u=0.278,
        wall_wood_u=0.260,
        roof_insulation_above_u=0.153,
        roof_metal_u=0.193,
        roof_attic_u=0.136,
        floor_mass_u=0.282,
        floor_steel_u=0.193,
        floor_wood_u=0.176,
        slab_unheated_r=1.76,
        slab_heated_r=2.64,
        window_u_fixed=2.04,
        window_u_operable=2.04,
        window_shgc=0.40,
        window_shgc_all=0.40,
        skylight_u=3.12,
        skylight_shgc=0.40,
        door_u_swinging=2.27,
        door_u_nonswinging=2.27,
    ),
    "7": EnvelopeRequirements(
        climate_zone="7",
        wall_mass_u=0.397,
        wall_metal_u=0.278,
        wall_steel_u=0.247,
        wall_wood_u=0.227,
        roof_insulation_above_u=0.138,
        roof_metal_u=0.159,
        roof_attic_u=0.119,
        floor_mass_u=0.265,
        floor_steel_u=0.176,
        floor_wood_u=0.159,
        slab_unheated_r=1.76,
        slab_heated_r=2.64,
        window_u_fixed=1.82,
        window_u_operable=1.82,
        window_shgc=0.45,
        window_shgc_all=0.45,
        skylight_u=2.84,
        skylight_shgc=0.40,
        door_u_swinging=1.99,
        door_u_nonswinging=1.99,
    ),
    "8": EnvelopeRequirements(
        climate_zone="8",
        wall_mass_u=0.352,
        wall_metal_u=0.227,
        wall_steel_u=0.210,
        wall_wood_u=0.193,
        roof_insulation_above_u=0.119,
        roof_metal_u=0.136,
        roof_attic_u=0.102,
        floor_mass_u=0.227,
        floor_steel_u=0.159,
        floor_wood_u=0.142,
        slab_unheated_r=2.64,
        slab_heated_r=3.52,
        window_u_fixed=1.59,
        window_u_operable=1.59,
        window_shgc=0.45,
        window_shgc_all=0.45,
        skylight_u=2.27,
        skylight_shgc=0.40,
        door_u_swinging=1.70,
        door_u_nonswinging=1.70,
    ),
}


# ASHRAE 90.1-2019 Lighting Power Density - Building Area Method (Table 9.5.1)
BUILDING_AREA_LPD: Dict[str, LightingRequirements] = {
    "automotive_facility": LightingRequirements("automotive_facility", 8.1, 0.75, "Automotive Facility"),
    "convention_center": LightingRequirements("convention_center", 12.5, 1.16, "Convention Center"),
    "courthouse": LightingRequirements("courthouse", 11.4, 1.06, "Courthouse"),
    "dining_bar": LightingRequirements("dining_bar", 10.0, 0.93, "Dining: Bar Lounge/Leisure"),
    "dining_cafeteria": LightingRequirements("dining_cafeteria", 9.4, 0.87, "Dining: Cafeteria/Fast Food"),
    "dining_family": LightingRequirements("dining_family", 10.2, 0.95, "Dining: Family"),
    "dormitory": LightingRequirements("dormitory", 6.1, 0.57, "Dormitory"),
    "exercise_center": LightingRequirements("exercise_center", 9.5, 0.88, "Exercise Center"),
    "fire_station": LightingRequirements("fire_station", 7.3, 0.68, "Fire Station"),
    "gymnasium": LightingRequirements("gymnasium", 10.8, 1.00, "Gymnasium"),
    "healthcare_clinic": LightingRequirements("healthcare_clinic", 9.7, 0.90, "Healthcare Clinic"),
    "hospital": LightingRequirements("hospital", 11.5, 1.07, "Hospital"),
    "hotel": LightingRequirements("hotel", 10.0, 0.93, "Hotel"),
    "library": LightingRequirements("library", 12.0, 1.11, "Library"),
    "manufacturing": LightingRequirements("manufacturing", 12.4, 1.15, "Manufacturing Facility"),
    "motel": LightingRequirements("motel", 8.8, 0.82, "Motel"),
    "motion_picture": LightingRequirements("motion_picture", 7.6, 0.71, "Motion Picture Theater"),
    "multifamily": LightingRequirements("multifamily", 5.8, 0.54, "Multifamily"),
    "museum": LightingRequirements("museum", 11.7, 1.09, "Museum"),
    "office": LightingRequirements("office", 9.0, 0.83, "Office"),
    "parking_garage": LightingRequirements("parking_garage", 2.3, 0.21, "Parking Garage"),
    "penitentiary": LightingRequirements("penitentiary", 10.5, 0.97, "Penitentiary"),
    "performing_arts": LightingRequirements("performing_arts", 14.9, 1.38, "Performing Arts Theater"),
    "police_station": LightingRequirements("police_station", 10.5, 0.97, "Police Station"),
    "post_office": LightingRequirements("post_office", 9.7, 0.90, "Post Office"),
    "religious": LightingRequirements("religious", 13.0, 1.21, "Religious Building"),
    "retail": LightingRequirements("retail", 12.4, 1.15, "Retail"),
    "school": LightingRequirements("school", 9.7, 0.90, "School/University"),
    "sports_arena": LightingRequirements("sports_arena", 10.1, 0.94, "Sports Arena"),
    "town_hall": LightingRequirements("town_hall", 10.7, 0.99, "Town Hall"),
    "transportation": LightingRequirements("transportation", 9.5, 0.88, "Transportation"),
    "warehouse": LightingRequirements("warehouse", 5.6, 0.52, "Warehouse"),
    "workshop": LightingRequirements("workshop", 15.1, 1.40, "Workshop"),
}


# ASHRAE 90.1-2019 Space-by-Space Lighting Power Density (Table 9.6.1)
SPACE_LPD: Dict[str, LightingRequirements] = {
    "office_enclosed": LightingRequirements("office_enclosed", 10.5, 0.98, "Office - Enclosed"),
    "office_open": LightingRequirements("office_open", 10.0, 0.93, "Office - Open Plan"),
    "conference": LightingRequirements("conference", 12.4, 1.15, "Conference/Meeting/Multipurpose"),
    "lobby_office": LightingRequirements("lobby_office", 9.0, 0.84, "Lobby - Office/General"),
    "lobby_hotel": LightingRequirements("lobby_hotel", 10.8, 1.00, "Lobby - Hotel"),
    "corridor": LightingRequirements("corridor", 7.2, 0.67, "Corridor"),
    "stairwell": LightingRequirements("stairwell", 6.7, 0.62, "Stairwell"),
    "restroom": LightingRequirements("restroom", 10.0, 0.93, "Restroom"),
    "electrical_mechanical": LightingRequirements("electrical_mechanical", 9.5, 0.88, "Electrical/Mechanical"),
    "classroom": LightingRequirements("classroom", 12.9, 1.20, "Classroom/Lecture/Training"),
    "computer_lab": LightingRequirements("computer_lab", 12.5, 1.16, "Computer Lab"),
    "laboratory": LightingRequirements("laboratory", 16.5, 1.53, "Laboratory"),
    "library_reading": LightingRequirements("library_reading", 11.0, 1.02, "Library - Reading Area"),
    "library_stacks": LightingRequirements("library_stacks", 16.4, 1.52, "Library - Stacks"),
    "retail_sales": LightingRequirements("retail_sales", 15.1, 1.40, "Sales Area"),
    "dining_area": LightingRequirements("dining_area", 8.6, 0.80, "Dining Area"),
    "food_prep": LightingRequirements("food_prep", 11.0, 1.02, "Food Preparation"),
    "guest_room": LightingRequirements("guest_room", 8.1, 0.75, "Guest Room"),
    "hospital_patient": LightingRequirements("hospital_patient", 7.2, 0.67, "Patient Room"),
    "hospital_exam": LightingRequirements("hospital_exam", 15.7, 1.46, "Exam/Treatment Room"),
    "hospital_nurse": LightingRequirements("hospital_nurse", 10.8, 1.00, "Nurses Station"),
    "hospital_operating": LightingRequirements("hospital_operating", 24.7, 2.29, "Operating Room"),
    "warehouse": LightingRequirements("warehouse", 8.3, 0.77, "Warehouse - Fine"),
    "warehouse_bulk": LightingRequirements("warehouse_bulk", 4.5, 0.42, "Warehouse - Bulk"),
    "manufacturing": LightingRequirements("manufacturing", 12.4, 1.15, "Manufacturing"),
    "gymnasium": LightingRequirements("gymnasium", 9.0, 0.84, "Gymnasium/Fitness"),
    "parking_indoor": LightingRequirements("parking_indoor", 2.0, 0.19, "Parking - Indoor"),
}


# HVAC Minimum Efficiency Requirements (Simplified from Tables 6.8.1)
HVAC_EFFICIENCY: Dict[str, List[HVACEfficiencyRequirements]] = {
    "unitary_ac": [
        HVACEfficiencyRequirements("Air Conditioner", "<19 kW", 14.0, 15.0, "EER/SEER", "Split/Single Package"),
        HVACEfficiencyRequirements("Air Conditioner", "19-40 kW", 12.0, 14.0, "EER/SEER", "Split/Single Package"),
        HVACEfficiencyRequirements("Air Conditioner", "40-70 kW", 11.5, 13.0, "EER/SEER", "Split/Single Package"),
        HVACEfficiencyRequirements("Air Conditioner", ">70 kW", 10.5, 12.0, "EER/SEER", "Split/Single Package"),
    ],
    "heat_pump": [
        HVACEfficiencyRequirements("Heat Pump - Cooling", "<19 kW", 14.0, 15.0, "EER/SEER", "Air Source"),
        HVACEfficiencyRequirements("Heat Pump - Cooling", "19-40 kW", 11.5, 13.5, "EER/SEER", "Air Source"),
        HVACEfficiencyRequirements("Heat Pump - Heating", "<19 kW", 8.2, 8.5, "HSPF", "Air Source"),
        HVACEfficiencyRequirements("Heat Pump - Heating", "19-40 kW", 3.3, 3.4, "COP", "Air Source"),
    ],
    "boiler": [
        HVACEfficiencyRequirements("Gas Boiler", "<88 kW", 82.0, 84.0, "Et%", "Hot Water"),
        HVACEfficiencyRequirements("Gas Boiler", ">88 kW", 80.0, 82.0, "Ec%", "Hot Water"),
        HVACEfficiencyRequirements("Oil Boiler", "<88 kW", 84.0, 86.0, "Et%", "Hot Water"),
        HVACEfficiencyRequirements("Oil Boiler", ">88 kW", 82.0, 84.0, "Ec%", "Hot Water"),
    ],
    "furnace": [
        HVACEfficiencyRequirements("Gas Furnace", "<66 kW", 80.0, 81.0, "AFUE", "Warm Air"),
        HVACEfficiencyRequirements("Gas Furnace", ">66 kW", 81.0, 82.0, "Et%", "Warm Air"),
        HVACEfficiencyRequirements("Oil Furnace", "<66 kW", 83.0, 84.0, "AFUE", "Warm Air"),
    ],
    "chiller": [
        HVACEfficiencyRequirements("Air-Cooled Chiller", "<528 kW", 10.1, 10.5, "IPLV", "All"),
        HVACEfficiencyRequirements("Air-Cooled Chiller", ">528 kW", 10.1, 10.5, "IPLV", "All"),
        HVACEfficiencyRequirements("Water-Cooled Chiller", "<264 kW", 5.75, 6.0, "COP", "Reciprocating"),
        HVACEfficiencyRequirements("Water-Cooled Chiller", "264-528 kW", 6.1, 6.4, "COP", "Screw/Scroll"),
        HVACEfficiencyRequirements("Water-Cooled Chiller", ">528 kW", 6.3, 6.5, "COP", "Centrifugal"),
    ],
}


def get_ashrae_envelope_requirements(climate_zone: str) -> EnvelopeRequirements:
    """
    Get ASHRAE 90.1-2019 envelope requirements for a climate zone.

    Args:
        climate_zone: ASHRAE climate zone (4A, 5A, 6A, 7, or 8)

    Returns:
        EnvelopeRequirements dataclass
    """
    # Normalize zone format
    zone = climate_zone.upper()
    if zone in ["4", "5", "6"]:
        zone = zone + "A"

    req = ENVELOPE_REQUIREMENTS.get(zone)
    if not req:
        # Default to Zone 6A if not found
        return ENVELOPE_REQUIREMENTS["6A"]
    return req


def get_ashrae_lighting_requirements(
    building_type: str = None,
    space_type: str = None,
) -> LightingRequirements:
    """
    Get ASHRAE 90.1-2019 lighting power density requirement.

    Args:
        building_type: Building type for Building Area Method
        space_type: Space type for Space-by-Space Method

    Returns:
        LightingRequirements dataclass
    """
    if space_type:
        req = SPACE_LPD.get(space_type.lower())
        if req:
            return req

    if building_type:
        req = BUILDING_AREA_LPD.get(building_type.lower())
        if req:
            return req

    # Default to office
    return BUILDING_AREA_LPD["office"]


def get_ashrae_hvac_requirements(equipment_type: str) -> List[HVACEfficiencyRequirements]:
    """
    Get ASHRAE 90.1-2019 HVAC efficiency requirements.

    Args:
        equipment_type: Type of HVAC equipment

    Returns:
        List of efficiency requirements by size
    """
    return HVAC_EFFICIENCY.get(equipment_type.lower(), [])


def check_envelope_compliance(
    climate_zone: str,
    wall_type: str,
    wall_u: float,
    roof_u: float,
    window_u: float,
    window_shgc: float,
) -> Dict[str, Dict]:
    """
    Check building envelope against ASHRAE 90.1-2019 requirements.
    """
    req = get_ashrae_envelope_requirements(climate_zone)

    # Select appropriate wall requirement
    wall_req = {
        "mass": req.wall_mass_u,
        "metal": req.wall_metal_u,
        "steel": req.wall_steel_u,
        "wood": req.wall_wood_u,
    }.get(wall_type.lower(), req.wall_steel_u)

    results = {
        "wall": {
            "value": wall_u,
            "requirement": wall_req,
            "compliant": wall_u <= wall_req,
            "margin": wall_req - wall_u,
        },
        "roof": {
            "value": roof_u,
            "requirement": req.roof_insulation_above_u,
            "compliant": roof_u <= req.roof_insulation_above_u,
            "margin": req.roof_insulation_above_u - roof_u,
        },
        "window_u": {
            "value": window_u,
            "requirement": req.window_u_fixed,
            "compliant": window_u <= req.window_u_fixed,
            "margin": req.window_u_fixed - window_u,
        },
        "window_shgc": {
            "value": window_shgc,
            "requirement": req.window_shgc,
            "compliant": window_shgc <= req.window_shgc,
            "margin": req.window_shgc - window_shgc,
        },
    }

    return results


def get_all_building_types() -> List[Dict]:
    """Get list of all building types with LPD values."""
    return [
        {"key": key, "name": req.description, "lpd": req.lpd_w_per_m2}
        for key, req in BUILDING_AREA_LPD.items()
    ]


def get_all_space_types() -> List[Dict]:
    """Get list of all space types with LPD values."""
    return [
        {"key": key, "name": req.description, "lpd": req.lpd_w_per_m2}
        for key, req in SPACE_LPD.items()
    ]
