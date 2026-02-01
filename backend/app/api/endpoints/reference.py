# -*- coding: utf-8 -*-
"""
Reference Data API Endpoints

Provides reference data for building types, provinces, climate zones, and code requirements.
"""

from fastapi import APIRouter, HTTPException
from typing import Dict, List, Any

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from compliance_engine import (
    get_all_provinces,
    get_all_cities_for_province,
    get_climate_zone_for_province,
    get_necb_envelope_requirements,
    get_necb_lighting_requirements,
    get_ashrae_envelope_requirements,
    get_ashrae_lighting_requirements,
    get_benchmark_eui,
)
from compliance_engine.necb_2020 import LIGHTING_LPD as NECB_LPD
from compliance_engine.ashrae_90_1 import BUILDING_AREA_LPD as ASHRAE_LPD

router = APIRouter()


# Building types with default values
BUILDING_TYPES = [
    {
        "id": "office",
        "name": "Office",
        "description": "Commercial office building",
        "defaults": {
            "occupancy_density": 0.05,
            "equipment_power_density": 11.0,
            "operating_hours_per_week": 55,
            "weekend_operation": False,
        }
    },
    {
        "id": "retail",
        "name": "Retail",
        "description": "Retail store or shopping center",
        "defaults": {
            "occupancy_density": 0.07,
            "equipment_power_density": 8.0,
            "operating_hours_per_week": 65,
            "weekend_operation": True,
        }
    },
    {
        "id": "school",
        "name": "School / Education",
        "description": "Primary or secondary school",
        "defaults": {
            "occupancy_density": 0.10,
            "equipment_power_density": 6.0,
            "operating_hours_per_week": 45,
            "weekend_operation": False,
        }
    },
    {
        "id": "warehouse",
        "name": "Warehouse",
        "description": "Storage and distribution facility",
        "defaults": {
            "occupancy_density": 0.01,
            "equipment_power_density": 3.0,
            "operating_hours_per_week": 60,
            "weekend_operation": True,
        }
    },
    {
        "id": "hotel",
        "name": "Hotel / Motel",
        "description": "Hospitality accommodation",
        "defaults": {
            "occupancy_density": 0.03,
            "equipment_power_density": 8.0,
            "operating_hours_per_week": 168,
            "weekend_operation": True,
        }
    },
    {
        "id": "healthcare",
        "name": "Healthcare / Clinic",
        "description": "Medical clinic or outpatient facility",
        "defaults": {
            "occupancy_density": 0.06,
            "equipment_power_density": 15.0,
            "operating_hours_per_week": 55,
            "weekend_operation": False,
        }
    },
    {
        "id": "hospital",
        "name": "Hospital",
        "description": "Full-service hospital",
        "defaults": {
            "occupancy_density": 0.04,
            "equipment_power_density": 25.0,
            "operating_hours_per_week": 168,
            "weekend_operation": True,
        }
    },
    {
        "id": "restaurant",
        "name": "Restaurant",
        "description": "Food service establishment",
        "defaults": {
            "occupancy_density": 0.15,
            "equipment_power_density": 20.0,
            "operating_hours_per_week": 70,
            "weekend_operation": True,
        }
    },
    {
        "id": "multifamily",
        "name": "Multifamily Residential",
        "description": "Apartment or condominium building",
        "defaults": {
            "occupancy_density": 0.04,
            "equipment_power_density": 5.0,
            "operating_hours_per_week": 168,
            "weekend_operation": True,
        }
    },
    {
        "id": "assembly",
        "name": "Assembly / Recreation",
        "description": "Community center, theater, or arena",
        "defaults": {
            "occupancy_density": 0.12,
            "equipment_power_density": 5.0,
            "operating_hours_per_week": 40,
            "weekend_operation": True,
        }
    },
]


# HVAC system options
HVAC_SYSTEMS = {
    "heating": [
        {"id": "gas_boiler", "name": "Gas Boiler", "typical_efficiency": 0.85, "unit": "Et"},
        {"id": "gas_furnace", "name": "Gas Furnace", "typical_efficiency": 0.92, "unit": "AFUE"},
        {"id": "electric", "name": "Electric Resistance", "typical_efficiency": 1.0, "unit": ""},
        {"id": "heat_pump", "name": "Heat Pump", "typical_efficiency": 3.5, "unit": "COP"},
        {"id": "district", "name": "District Heating", "typical_efficiency": 0.90, "unit": ""},
    ],
    "cooling": [
        {"id": "chiller", "name": "Chiller", "typical_efficiency": 5.5, "unit": "COP"},
        {"id": "dx", "name": "DX / Package Unit", "typical_efficiency": 3.5, "unit": "COP"},
        {"id": "none", "name": "No Mechanical Cooling", "typical_efficiency": 0, "unit": ""},
    ],
    "ventilation": [
        {"id": "cav", "name": "Constant Air Volume (CAV)", "description": "Fixed airflow rate"},
        {"id": "vav", "name": "Variable Air Volume (VAV)", "description": "Modulated airflow"},
        {"id": "doas", "name": "Dedicated Outdoor Air (DOAS)", "description": "Decoupled ventilation"},
    ],
}


@router.get("/provinces")
async def get_provinces() -> List[Dict[str, Any]]:
    """Get list of all Canadian provinces with climate data."""
    return get_all_provinces()


@router.get("/provinces/{province_code}/cities")
async def get_cities(province_code: str) -> Dict[str, Any]:
    """Get cities with climate data for a province."""
    try:
        cities = get_all_cities_for_province(province_code)
        return {
            "province": province_code,
            "cities": cities,
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/provinces/{province_code}/climate")
async def get_climate(province_code: str, city: str = None) -> Dict[str, Any]:
    """Get climate zone data for a province/city."""
    try:
        climate = get_climate_zone_for_province(province_code, city)
        return {
            "province": climate.province,
            "province_code": climate.province_code,
            "city": climate.city,
            "necb_zone": climate.necb_zone,
            "ashrae_zone": climate.ashrae_zone,
            "hdd_18": climate.hdd_18,
            "cdd_10": climate.cdd_10,
            "winter_design_temp": climate.winter_design_temp,
            "summer_design_temp": climate.summer_design_temp,
            "latitude": climate.latitude,
            "longitude": climate.longitude,
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/building-types")
async def get_building_types() -> List[Dict[str, Any]]:
    """Get list of supported building types with defaults."""
    return BUILDING_TYPES


@router.get("/hvac-systems")
async def get_hvac_systems() -> Dict[str, List[Dict[str, Any]]]:
    """Get HVAC system options."""
    return HVAC_SYSTEMS


@router.get("/requirements/necb/{climate_zone}")
async def get_necb_requirements(climate_zone: str) -> Dict[str, Any]:
    """Get NECB 2020 requirements for a climate zone."""
    try:
        envelope = get_necb_envelope_requirements(climate_zone)
        return {
            "climate_zone": climate_zone,
            "code": "NECB 2020",
            "envelope": {
                "wall_u_value": envelope.wall_u_value,
                "roof_u_value": envelope.roof_u_value,
                "floor_u_value": envelope.floor_u_value,
                "window_u_value": envelope.window_u_value,
                "window_shgc_max": envelope.window_shgc_max,
                "max_fdwr": envelope.max_fdwr,
                "slab_r_value": envelope.slab_r_value,
            },
            "units": {
                "u_value": "W/(m²·K)",
                "r_value": "m²·K/W",
                "fdwr": "%",
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/requirements/ashrae/{climate_zone}")
async def get_ashrae_requirements(climate_zone: str) -> Dict[str, Any]:
    """Get ASHRAE 90.1-2019 requirements for a climate zone."""
    try:
        envelope = get_ashrae_envelope_requirements(climate_zone)
        return {
            "climate_zone": climate_zone,
            "code": "ASHRAE 90.1-2019",
            "envelope": {
                "wall_mass_u": envelope.wall_mass_u,
                "wall_steel_u": envelope.wall_steel_u,
                "wall_wood_u": envelope.wall_wood_u,
                "roof_u": envelope.roof_insulation_above_u,
                "window_u": envelope.window_u_fixed,
                "window_shgc": envelope.window_shgc,
            },
            "units": {
                "u_value": "W/(m²·K)",
            }
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/lighting-lpd")
async def get_lighting_lpd(code: str = "NECB 2020") -> Dict[str, Any]:
    """Get lighting power density allowances by space type."""
    if code == "NECB 2020":
        lpd_data = {
            key: {"lpd_w_m2": req.lpd_w_per_m2, "description": req.description}
            for key, req in NECB_LPD.items()
        }
    else:
        lpd_data = {
            key: {"lpd_w_m2": req.lpd_w_per_m2, "description": req.description}
            for key, req in ASHRAE_LPD.items()
        }

    return {
        "code": code,
        "unit": "W/m²",
        "space_types": lpd_data,
    }


@router.get("/benchmarks/{building_type}")
async def get_benchmarks(building_type: str, floor_area: float = 5000) -> Dict[str, Any]:
    """Get energy benchmarks for a building type."""
    try:
        benchmarks = get_benchmark_eui(building_type, floor_area)
        return {
            "building_type": building_type,
            "floor_area_m2": floor_area,
            "benchmarks": {
                "median": benchmarks["median"],
                "good": benchmarks["good"],
                "excellent": benchmarks["excellent"],
            },
            "unit": "kWh/m²/year",
            "source": "NRCan Energy Benchmarking, ENERGY STAR Portfolio Manager",
        }
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/typical-values/{building_type}")
async def get_typical_values(
    building_type: str,
    province: str = "ON",
) -> Dict[str, Any]:
    """Get typical envelope and system values for a building type and location."""
    try:
        climate = get_climate_zone_for_province(province)

        # Typical values based on current code minimums + 10%
        envelope = get_necb_envelope_requirements(climate.necb_zone)

        return {
            "building_type": building_type,
            "province": province,
            "climate_zone": climate.necb_zone,
            "typical_values": {
                "wall_r_value": round(1.1 / envelope.wall_u_value, 2),
                "roof_r_value": round(1.1 / envelope.roof_u_value, 2),
                "window_u_value": round(envelope.window_u_value * 0.9, 2),
                "window_shgc": 0.35,
                "window_to_wall_ratio": 0.35,
                "infiltration_ach": 0.20,
            },
            "code_minimum": {
                "wall_r_value": round(1.0 / envelope.wall_u_value, 2),
                "roof_r_value": round(1.0 / envelope.roof_u_value, 2),
                "window_u_value": envelope.window_u_value,
                "window_shgc": envelope.window_shgc_max,
                "max_fdwr": envelope.max_fdwr,
            },
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
