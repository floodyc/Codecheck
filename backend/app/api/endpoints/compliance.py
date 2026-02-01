# -*- coding: utf-8 -*-
"""
Compliance Check API Endpoints

Main endpoints for building energy code compliance checking.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..'))

from compliance_engine import (
    check_building_compliance,
    BuildingInput,
    predict_eui,
    get_climate_zone_for_province,
)

router = APIRouter()


class BuildingRequest(BaseModel):
    """Request model for building compliance check"""

    # Basic building info
    building_type: str = Field(..., description="Type of building (office, retail, school, etc.)")
    floor_area_m2: float = Field(..., gt=0, description="Total floor area in square meters")
    num_floors: int = Field(..., ge=1, description="Number of floors/storeys")
    year_built: int = Field(default=2024, ge=1900, le=2030, description="Year of construction")

    # Location
    province: str = Field(..., description="Canadian province code (ON, BC, AB, etc.)")
    city: Optional[str] = Field(default=None, description="City name for more precise climate data")

    # Building envelope
    wall_r_value: float = Field(..., gt=0, description="Wall R-value in m²·K/W")
    roof_r_value: float = Field(..., gt=0, description="Roof R-value in m²·K/W")
    window_u_value: float = Field(..., gt=0, description="Window U-value in W/(m²·K)")
    window_shgc: float = Field(..., ge=0, le=1, description="Window solar heat gain coefficient")
    window_to_wall_ratio: float = Field(..., ge=0, le=1, description="Window-to-wall ratio (0-1)")
    infiltration_ach: float = Field(default=0.25, ge=0, description="Air changes per hour at 75 Pa")

    # HVAC system
    heating_system: str = Field(
        default="gas_boiler",
        description="Heating system type (gas_boiler, electric, heat_pump, district)"
    )
    cooling_system: str = Field(
        default="dx",
        description="Cooling system type (chiller, dx, none)"
    )
    ventilation_type: str = Field(
        default="vav",
        description="Ventilation type (cav, vav, doas)"
    )
    has_energy_recovery: bool = Field(default=False, description="Has heat/energy recovery ventilation")
    heating_efficiency: float = Field(
        default=0.85,
        gt=0,
        description="Heating efficiency (AFUE for gas, COP for heat pump)"
    )
    cooling_efficiency: float = Field(
        default=3.5,
        gt=0,
        description="Cooling efficiency (COP or EER)"
    )

    # Lighting and equipment
    lighting_power_density: float = Field(..., ge=0, description="Installed LPD in W/m²")
    equipment_power_density: float = Field(default=10.0, ge=0, description="Plug load density in W/m²")
    occupancy_density: float = Field(default=0.05, ge=0, description="Occupancy in people/m²")

    # Schedule
    operating_hours_per_week: float = Field(default=50, ge=0, le=168, description="Weekly operating hours")
    weekend_operation: bool = Field(default=False, description="Building operates on weekends")

    # Optional features
    has_solar_pv: bool = Field(default=False, description="Has solar photovoltaic system")
    pv_capacity_kw: float = Field(default=0, ge=0, description="Solar PV capacity in kW")
    has_demand_control_ventilation: bool = Field(default=False, description="Has CO2-based DCV")
    has_daylighting_controls: bool = Field(default=False, description="Has automatic daylighting controls")

    # Compliance options
    code_standard: str = Field(
        default="NECB 2020",
        description="Code standard to check against (NECB 2020 or ASHRAE 90.1-2019)"
    )


class ComplianceResponse(BaseModel):
    """Response model for compliance check"""
    success: bool
    data: Dict[str, Any]
    message: str


@router.post("/check", response_model=ComplianceResponse)
async def check_compliance(request: BuildingRequest) -> ComplianceResponse:
    """
    Check building energy code compliance.

    Analyzes the building against NECB 2020 or ASHRAE 90.1-2019 requirements
    and returns a comprehensive compliance report with probability scoring.
    """
    try:
        # Get climate data
        climate = get_climate_zone_for_province(request.province, request.city)

        # Create building input
        building = BuildingInput(
            building_type=request.building_type,
            floor_area_m2=request.floor_area_m2,
            num_floors=request.num_floors,
            year_built=request.year_built,
            province=request.province,
            city=request.city or climate.city,
            climate_zone=climate.necb_zone,
            hdd_18=climate.hdd_18,
            cdd_10=climate.cdd_10,
            wall_r_value=request.wall_r_value,
            roof_r_value=request.roof_r_value,
            window_u_value=request.window_u_value,
            window_shgc=request.window_shgc,
            window_to_wall_ratio=request.window_to_wall_ratio,
            infiltration_ach=request.infiltration_ach,
            heating_system=request.heating_system,
            cooling_system=request.cooling_system,
            ventilation_type=request.ventilation_type,
            has_energy_recovery=request.has_energy_recovery,
            heating_efficiency=request.heating_efficiency,
            cooling_efficiency=request.cooling_efficiency,
            lighting_power_density=request.lighting_power_density,
            equipment_power_density=request.equipment_power_density,
            occupancy_density=request.occupancy_density,
            operating_hours_per_week=request.operating_hours_per_week,
            weekend_operation=request.weekend_operation,
            has_solar_pv=request.has_solar_pv,
            pv_capacity_kw=request.pv_capacity_kw,
            has_demand_control_ventilation=request.has_demand_control_ventilation,
            has_daylighting_controls=request.has_daylighting_controls,
        )

        # Run compliance check
        result = check_building_compliance(building, request.code_standard)

        return ComplianceResponse(
            success=True,
            data=result.to_dict(),
            message=f"Compliance check completed. Probability: {result.compliance_probability*100:.1f}%"
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Compliance check failed: {str(e)}")


@router.post("/energy-prediction")
async def predict_energy(request: BuildingRequest) -> Dict[str, Any]:
    """
    Predict building energy use intensity.

    Returns predicted EUI and breakdown by end-use category.
    """
    try:
        climate = get_climate_zone_for_province(request.province, request.city)

        building = BuildingInput(
            building_type=request.building_type,
            floor_area_m2=request.floor_area_m2,
            num_floors=request.num_floors,
            year_built=request.year_built,
            province=request.province,
            city=request.city or climate.city,
            climate_zone=climate.necb_zone,
            hdd_18=climate.hdd_18,
            cdd_10=climate.cdd_10,
            wall_r_value=request.wall_r_value,
            roof_r_value=request.roof_r_value,
            window_u_value=request.window_u_value,
            window_shgc=request.window_shgc,
            window_to_wall_ratio=request.window_to_wall_ratio,
            infiltration_ach=request.infiltration_ach,
            heating_system=request.heating_system,
            cooling_system=request.cooling_system,
            ventilation_type=request.ventilation_type,
            has_energy_recovery=request.has_energy_recovery,
            heating_efficiency=request.heating_efficiency,
            cooling_efficiency=request.cooling_efficiency,
            lighting_power_density=request.lighting_power_density,
            equipment_power_density=request.equipment_power_density,
            occupancy_density=request.occupancy_density,
            operating_hours_per_week=request.operating_hours_per_week,
            weekend_operation=request.weekend_operation,
            has_solar_pv=request.has_solar_pv,
            pv_capacity_kw=request.pv_capacity_kw,
            has_demand_control_ventilation=request.has_demand_control_ventilation,
            has_daylighting_controls=request.has_daylighting_controls,
        )

        prediction = predict_eui(building)

        return {
            "success": True,
            "data": prediction.to_dict(),
            "climate_zone": climate.necb_zone,
            "hdd_18": climate.hdd_18,
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@router.get("/quick-check")
async def quick_compliance_check(
    province: str,
    building_type: str = "office",
    floor_area: float = 5000,
    wall_r: float = 3.5,
    roof_r: float = 5.0,
    window_u: float = 1.8,
    window_shgc: float = 0.35,
    wwr: float = 0.35,
    lpd: float = 9.0,
) -> Dict[str, Any]:
    """
    Quick compliance check with simplified parameters.

    For rapid assessment without full building details.
    """
    try:
        climate = get_climate_zone_for_province(province)

        building = BuildingInput(
            building_type=building_type,
            floor_area_m2=floor_area,
            num_floors=max(1, int(floor_area / 2000)),
            year_built=2024,
            province=province,
            city=climate.city,
            climate_zone=climate.necb_zone,
            hdd_18=climate.hdd_18,
            cdd_10=climate.cdd_10,
            wall_r_value=wall_r,
            roof_r_value=roof_r,
            window_u_value=window_u,
            window_shgc=window_shgc,
            window_to_wall_ratio=wwr,
            infiltration_ach=0.25,
            heating_system="gas_boiler",
            cooling_system="dx",
            ventilation_type="vav",
            has_energy_recovery=False,
            heating_efficiency=0.85,
            cooling_efficiency=3.5,
            lighting_power_density=lpd,
            equipment_power_density=10.0,
            occupancy_density=0.05,
            operating_hours_per_week=50,
            weekend_operation=False,
        )

        result = check_building_compliance(building, "NECB 2020")

        return {
            "success": True,
            "compliance_probability": round(result.compliance_probability * 100, 1),
            "compliance_level": result.compliance_level.value,
            "overall_score": round(result.overall_score, 1),
            "climate_zone": climate.necb_zone,
            "critical_issues_count": len(result.critical_issues),
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
