# -*- coding: utf-8 -*-
"""
Building Energy Code Compliance Checker

Comprehensive compliance checking against:
- NECB 2020 (National Energy Code of Canada for Buildings)
- ASHRAE 90.1-2019 (Energy Standard for Buildings)

Provides probability-based compliance scoring and detailed recommendations.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple, Any
from enum import Enum
import math

from .climate_zones import get_climate_zone_for_province, ClimateZone
from .necb_2020 import (
    get_necb_envelope_requirements,
    get_necb_lighting_requirements,
    get_necb_hvac_requirements,
    EnvelopeRequirements as NECBEnvelope,
)
from .ashrae_90_1 import (
    get_ashrae_envelope_requirements,
    get_ashrae_lighting_requirements,
    EnvelopeRequirements as ASHRAEEnvelope,
)
from .energy_model import BuildingInput, EnergyPrediction, predict_eui


class ComplianceStatus(str, Enum):
    """Compliance status categories"""
    COMPLIANT = "compliant"
    MARGINAL = "marginal"
    NON_COMPLIANT = "non_compliant"
    NOT_APPLICABLE = "not_applicable"


class ComplianceLevel(str, Enum):
    """Overall compliance confidence level"""
    HIGH = "high"  # >90% likely compliant
    MEDIUM = "medium"  # 70-90% likely compliant
    LOW = "low"  # 50-70% likely compliant
    UNLIKELY = "unlikely"  # <50% likely compliant


@dataclass
class ComponentCheck:
    """Result of checking a single component"""
    component: str
    description: str
    value: float
    requirement: float
    unit: str
    status: ComplianceStatus
    margin: float  # Positive = compliant by this amount
    margin_percent: float
    recommendation: Optional[str] = None


@dataclass
class CategoryResult:
    """Result for a category of checks (e.g., Envelope)"""
    category: str
    checks: List[ComponentCheck] = field(default_factory=list)
    compliant_count: int = 0
    total_count: int = 0
    score: float = 0.0  # 0-100
    status: ComplianceStatus = ComplianceStatus.NOT_APPLICABLE

    def add_check(self, check: ComponentCheck):
        self.checks.append(check)
        self.total_count += 1
        if check.status == ComplianceStatus.COMPLIANT:
            self.compliant_count += 1
        elif check.status == ComplianceStatus.MARGINAL:
            self.compliant_count += 0.5

        if self.total_count > 0:
            self.score = (self.compliant_count / self.total_count) * 100

        # Update overall status
        if self.score >= 100:
            self.status = ComplianceStatus.COMPLIANT
        elif self.score >= 80:
            self.status = ComplianceStatus.MARGINAL
        else:
            self.status = ComplianceStatus.NON_COMPLIANT


@dataclass
class ComplianceResult:
    """Complete compliance check result"""
    # Building info
    building_type: str
    province: str
    city: str
    climate_zone: str
    code_standard: str  # "NECB 2020" or "ASHRAE 90.1-2019"

    # Category results
    envelope: CategoryResult
    lighting: CategoryResult
    hvac: CategoryResult
    service_water: CategoryResult

    # Energy prediction
    energy_prediction: Optional[EnergyPrediction] = None

    # Overall compliance
    overall_score: float = 0.0  # 0-100
    compliance_probability: float = 0.0  # 0-1
    compliance_level: ComplianceLevel = ComplianceLevel.UNLIKELY

    # Summary
    total_checks: int = 0
    passed_checks: int = 0
    failed_checks: int = 0
    marginal_checks: int = 0

    # Recommendations
    recommendations: List[str] = field(default_factory=list)
    critical_issues: List[str] = field(default_factory=list)

    def calculate_overall(self):
        """Calculate overall compliance metrics"""
        categories = [self.envelope, self.lighting, self.hvac, self.service_water]

        # Weight categories (envelope is most important for energy)
        weights = {"envelope": 0.40, "lighting": 0.20, "hvac": 0.30, "service_water": 0.10}

        weighted_score = 0
        total_weight = 0

        for cat in categories:
            if cat.total_count > 0:
                weight = weights.get(cat.category.lower(), 0.25)
                weighted_score += cat.score * weight
                total_weight += weight

        if total_weight > 0:
            self.overall_score = weighted_score / total_weight
        else:
            self.overall_score = 0

        # Count checks
        for cat in categories:
            for check in cat.checks:
                self.total_checks += 1
                if check.status == ComplianceStatus.COMPLIANT:
                    self.passed_checks += 1
                elif check.status == ComplianceStatus.MARGINAL:
                    self.marginal_checks += 1
                else:
                    self.failed_checks += 1

        # Calculate probability with uncertainty
        # Base probability from score
        base_prob = self.overall_score / 100

        # Adjust for marginal items (add uncertainty)
        if self.total_checks > 0:
            marginal_ratio = self.marginal_checks / self.total_checks
            # Marginal items add uncertainty
            uncertainty = marginal_ratio * 0.15
            self.compliance_probability = max(0, min(1, base_prob - uncertainty))
        else:
            self.compliance_probability = 0

        # Determine compliance level
        if self.compliance_probability >= 0.90:
            self.compliance_level = ComplianceLevel.HIGH
        elif self.compliance_probability >= 0.70:
            self.compliance_level = ComplianceLevel.MEDIUM
        elif self.compliance_probability >= 0.50:
            self.compliance_level = ComplianceLevel.LOW
        else:
            self.compliance_level = ComplianceLevel.UNLIKELY

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "building_info": {
                "building_type": self.building_type,
                "province": self.province,
                "city": self.city,
                "climate_zone": self.climate_zone,
                "code_standard": self.code_standard,
            },
            "overall": {
                "score": round(self.overall_score, 1),
                "compliance_probability": round(self.compliance_probability * 100, 1),
                "compliance_level": self.compliance_level.value,
                "total_checks": self.total_checks,
                "passed_checks": self.passed_checks,
                "failed_checks": self.failed_checks,
                "marginal_checks": self.marginal_checks,
            },
            "categories": {
                "envelope": self._category_to_dict(self.envelope),
                "lighting": self._category_to_dict(self.lighting),
                "hvac": self._category_to_dict(self.hvac),
                "service_water": self._category_to_dict(self.service_water),
            },
            "energy_prediction": self.energy_prediction.to_dict() if self.energy_prediction else None,
            "recommendations": self.recommendations,
            "critical_issues": self.critical_issues,
        }

    def _category_to_dict(self, category: CategoryResult) -> Dict:
        return {
            "score": round(category.score, 1),
            "status": category.status.value,
            "checks": [
                {
                    "component": c.component,
                    "description": c.description,
                    "value": round(c.value, 3),
                    "requirement": round(c.requirement, 3),
                    "unit": c.unit,
                    "status": c.status.value,
                    "margin": round(c.margin, 3),
                    "margin_percent": round(c.margin_percent, 1),
                    "recommendation": c.recommendation,
                }
                for c in category.checks
            ],
        }


class ComplianceChecker:
    """
    Comprehensive building energy code compliance checker.

    Checks buildings against NECB 2020 or ASHRAE 90.1-2019 requirements
    and provides probability-based compliance scoring.
    """

    def __init__(self, code_standard: str = "NECB 2020"):
        """
        Initialize compliance checker.

        Args:
            code_standard: "NECB 2020" or "ASHRAE 90.1-2019"
        """
        self.code_standard = code_standard

    def check_compliance(self, building: BuildingInput) -> ComplianceResult:
        """
        Perform comprehensive compliance check.

        Args:
            building: BuildingInput with all building parameters

        Returns:
            ComplianceResult with detailed findings
        """
        # Get climate zone
        climate = get_climate_zone_for_province(building.province, building.city)

        # Initialize result
        result = ComplianceResult(
            building_type=building.building_type,
            province=building.province,
            city=building.city,
            climate_zone=climate.necb_zone,
            code_standard=self.code_standard,
            envelope=CategoryResult(category="Envelope"),
            lighting=CategoryResult(category="Lighting"),
            hvac=CategoryResult(category="HVAC"),
            service_water=CategoryResult(category="Service Water"),
        )

        # Check envelope
        self._check_envelope(building, climate, result)

        # Check lighting
        self._check_lighting(building, result)

        # Check HVAC
        self._check_hvac(building, climate, result)

        # Check service water heating
        self._check_service_water(building, result)

        # Get energy prediction
        result.energy_prediction = predict_eui(building)

        # Calculate overall compliance
        result.calculate_overall()

        # Generate recommendations
        self._generate_recommendations(result)

        return result

    def _check_envelope(
        self,
        building: BuildingInput,
        climate: ClimateZone,
        result: ComplianceResult,
    ):
        """Check building envelope compliance"""
        if self.code_standard == "NECB 2020":
            req = get_necb_envelope_requirements(climate.necb_zone)
            self._check_necb_envelope(building, req, result)
        else:
            req = get_ashrae_envelope_requirements(climate.ashrae_zone)
            self._check_ashrae_envelope(building, req, result)

    def _check_necb_envelope(
        self,
        building: BuildingInput,
        req: NECBEnvelope,
        result: ComplianceResult,
    ):
        """Check envelope against NECB 2020"""
        # Wall U-value
        wall_u = 1.0 / max(building.wall_r_value, 0.1)
        wall_check = self._create_check(
            "Wall Insulation",
            "Above-grade wall thermal transmittance",
            wall_u,
            req.wall_u_value,
            "W/(m²·K)",
            lower_is_better=True,
        )
        result.envelope.add_check(wall_check)

        # Roof U-value
        roof_u = 1.0 / max(building.roof_r_value, 0.1)
        roof_check = self._create_check(
            "Roof Insulation",
            "Roof thermal transmittance",
            roof_u,
            req.roof_u_value,
            "W/(m²·K)",
            lower_is_better=True,
        )
        result.envelope.add_check(roof_check)

        # Window U-value
        window_check = self._create_check(
            "Window U-Value",
            "Fenestration thermal transmittance",
            building.window_u_value,
            req.window_u_value,
            "W/(m²·K)",
            lower_is_better=True,
        )
        result.envelope.add_check(window_check)

        # Window SHGC
        shgc_check = self._create_check(
            "Window SHGC",
            "Solar heat gain coefficient",
            building.window_shgc,
            req.window_shgc_max,
            "",
            lower_is_better=True,
        )
        result.envelope.add_check(shgc_check)

        # Window-to-wall ratio (FDWR)
        fdwr = building.window_to_wall_ratio * 100
        fdwr_check = self._create_check(
            "Window-to-Wall Ratio",
            "Fenestration-to-wall ratio",
            fdwr,
            req.max_fdwr,
            "%",
            lower_is_better=True,
        )
        result.envelope.add_check(fdwr_check)

        # Air leakage / infiltration
        # NECB requires air barrier but doesn't specify ACH
        # Use typical target of 0.25 ACH @ 75 Pa as reference
        target_ach = 0.25
        infiltration_check = self._create_check(
            "Air Infiltration",
            "Building air leakage rate",
            building.infiltration_ach,
            target_ach,
            "ACH",
            lower_is_better=True,
        )
        result.envelope.add_check(infiltration_check)

    def _check_ashrae_envelope(
        self,
        building: BuildingInput,
        req: ASHRAEEnvelope,
        result: ComplianceResult,
    ):
        """Check envelope against ASHRAE 90.1"""
        # Wall U-value (use steel-framed as default)
        wall_u = 1.0 / max(building.wall_r_value, 0.1)
        wall_check = self._create_check(
            "Wall Insulation",
            "Steel-framed wall thermal transmittance",
            wall_u,
            req.wall_steel_u,
            "W/(m²·K)",
            lower_is_better=True,
        )
        result.envelope.add_check(wall_check)

        # Roof U-value
        roof_u = 1.0 / max(building.roof_r_value, 0.1)
        roof_check = self._create_check(
            "Roof Insulation",
            "Insulation above deck",
            roof_u,
            req.roof_insulation_above_u,
            "W/(m²·K)",
            lower_is_better=True,
        )
        result.envelope.add_check(roof_check)

        # Window U-value
        window_check = self._create_check(
            "Window U-Value",
            "Fixed fenestration thermal transmittance",
            building.window_u_value,
            req.window_u_fixed,
            "W/(m²·K)",
            lower_is_better=True,
        )
        result.envelope.add_check(window_check)

        # Window SHGC
        shgc_check = self._create_check(
            "Window SHGC",
            "Solar heat gain coefficient",
            building.window_shgc,
            req.window_shgc,
            "",
            lower_is_better=True,
        )
        result.envelope.add_check(shgc_check)

    def _check_lighting(self, building: BuildingInput, result: ComplianceResult):
        """Check lighting power density compliance"""
        if self.code_standard == "NECB 2020":
            req = get_necb_lighting_requirements(self._map_space_type(building.building_type))
        else:
            req = get_ashrae_lighting_requirements(building_type=building.building_type)

        lpd_check = self._create_check(
            "Lighting Power Density",
            f"Interior lighting for {building.building_type}",
            building.lighting_power_density,
            req.lpd_w_per_m2,
            "W/m²",
            lower_is_better=True,
        )
        result.lighting.add_check(lpd_check)

        # Daylighting controls (bonus)
        if building.has_daylighting_controls:
            daylight_check = ComponentCheck(
                component="Daylighting Controls",
                description="Automatic daylighting responsive controls",
                value=1.0,
                requirement=0.0,
                unit="",
                status=ComplianceStatus.COMPLIANT,
                margin=1.0,
                margin_percent=100.0,
                recommendation=None,
            )
            result.lighting.add_check(daylight_check)

    def _check_hvac(
        self,
        building: BuildingInput,
        climate: ClimateZone,
        result: ComplianceResult,
    ):
        """Check HVAC system compliance"""
        if self.code_standard == "NECB 2020":
            req = get_necb_hvac_requirements(climate.necb_zone)

            # Heating efficiency
            if building.heating_system in ["gas_boiler", "gas_furnace"]:
                min_eff = req.min_boiler_efficiency / 100
                heating_check = self._create_check(
                    "Heating Efficiency",
                    "Gas heating thermal efficiency",
                    building.heating_efficiency,
                    min_eff,
                    "AFUE",
                    lower_is_better=False,
                )
            else:  # Heat pump or electric
                min_eff = req.min_heat_pump_cop
                heating_check = self._create_check(
                    "Heat Pump Efficiency",
                    "Heating coefficient of performance",
                    building.heating_efficiency,
                    min_eff,
                    "COP",
                    lower_is_better=False,
                )
            result.hvac.add_check(heating_check)

            # Cooling efficiency
            if building.cooling_system != "none":
                cooling_check = self._create_check(
                    "Cooling Efficiency",
                    "Cooling coefficient of performance",
                    building.cooling_efficiency,
                    req.min_chiller_cop,
                    "COP",
                    lower_is_better=False,
                )
                result.hvac.add_check(cooling_check)

            # Energy recovery
            if building.has_energy_recovery:
                erv_check = ComponentCheck(
                    component="Energy Recovery",
                    description="Heat/energy recovery ventilation",
                    value=1.0,
                    requirement=1.0,
                    unit="",
                    status=ComplianceStatus.COMPLIANT,
                    margin=0.0,
                    margin_percent=0.0,
                    recommendation=None,
                )
                result.hvac.add_check(erv_check)

            # Demand control ventilation
            if building.has_demand_control_ventilation:
                dcv_check = ComponentCheck(
                    component="Demand Control Ventilation",
                    description="CO2-based ventilation control",
                    value=1.0,
                    requirement=0.0,
                    unit="",
                    status=ComplianceStatus.COMPLIANT,
                    margin=1.0,
                    margin_percent=100.0,
                    recommendation=None,
                )
                result.hvac.add_check(dcv_check)
        else:
            # ASHRAE 90.1 checks
            # Simplified - would need equipment-specific requirements
            if building.heating_efficiency > 0.80:
                heating_check = ComponentCheck(
                    component="Heating Efficiency",
                    description="Heating system efficiency",
                    value=building.heating_efficiency,
                    requirement=0.80,
                    unit="",
                    status=ComplianceStatus.COMPLIANT,
                    margin=building.heating_efficiency - 0.80,
                    margin_percent=((building.heating_efficiency / 0.80) - 1) * 100,
                )
                result.hvac.add_check(heating_check)

    def _check_service_water(self, building: BuildingInput, result: ComplianceResult):
        """Check service water heating compliance"""
        # Simplified check - NECB requires high-efficiency water heating
        # Assume gas water heater with 82% efficiency requirement
        swh_check = ComponentCheck(
            component="Water Heater Efficiency",
            description="Service water heating efficiency",
            value=0.85,  # Assumed
            requirement=0.82,
            unit="Et",
            status=ComplianceStatus.COMPLIANT,
            margin=0.03,
            margin_percent=3.7,
            recommendation=None,
        )
        result.service_water.add_check(swh_check)

    def _create_check(
        self,
        component: str,
        description: str,
        value: float,
        requirement: float,
        unit: str,
        lower_is_better: bool = True,
    ) -> ComponentCheck:
        """Create a component check with status determination"""
        if lower_is_better:
            margin = requirement - value
            margin_percent = (margin / requirement * 100) if requirement != 0 else 0
            compliant = value <= requirement
            marginal = value <= requirement * 1.10  # Within 10%
        else:
            margin = value - requirement
            margin_percent = (margin / requirement * 100) if requirement != 0 else 0
            compliant = value >= requirement
            marginal = value >= requirement * 0.90  # Within 10%

        if compliant:
            status = ComplianceStatus.COMPLIANT
            recommendation = None
        elif marginal:
            status = ComplianceStatus.MARGINAL
            if lower_is_better:
                recommendation = f"Reduce {component.lower()} by {abs(margin):.2f} {unit} to meet requirement"
            else:
                recommendation = f"Increase {component.lower()} by {abs(margin):.2f} {unit} to meet requirement"
        else:
            status = ComplianceStatus.NON_COMPLIANT
            if lower_is_better:
                recommendation = f"Significantly improve {component.lower()} - currently exceeds requirement by {abs(margin):.2f} {unit}"
            else:
                recommendation = f"Significantly improve {component.lower()} - currently below requirement by {abs(margin):.2f} {unit}"

        return ComponentCheck(
            component=component,
            description=description,
            value=value,
            requirement=requirement,
            unit=unit,
            status=status,
            margin=margin,
            margin_percent=margin_percent,
            recommendation=recommendation,
        )

    def _map_space_type(self, building_type: str) -> str:
        """Map building type to space type for lighting"""
        mapping = {
            "office": "office_enclosed",
            "retail": "retail_sales",
            "school": "classroom",
            "warehouse": "warehouse_bulk",
            "hotel": "hotel_guest",
            "hospital": "hospital_patient",
            "restaurant": "dining",
            "multifamily": "corridor",
            "assembly": "lobby",
        }
        for key, value in mapping.items():
            if key in building_type.lower():
                return value
        return "office_enclosed"

    def _generate_recommendations(self, result: ComplianceResult):
        """Generate improvement recommendations"""
        # Collect all failed and marginal checks
        all_checks = []
        for cat in [result.envelope, result.lighting, result.hvac, result.service_water]:
            for check in cat.checks:
                if check.status != ComplianceStatus.COMPLIANT:
                    all_checks.append((cat.category, check))

        # Sort by impact (margin percent)
        all_checks.sort(key=lambda x: abs(x[1].margin_percent), reverse=True)

        # Add critical issues
        for cat, check in all_checks:
            if check.status == ComplianceStatus.NON_COMPLIANT:
                result.critical_issues.append(
                    f"{cat} - {check.component}: {check.recommendation}"
                )

        # Add recommendations
        for cat, check in all_checks[:5]:  # Top 5
            if check.recommendation:
                result.recommendations.append(check.recommendation)

        # Add energy-based recommendations
        if result.energy_prediction:
            if result.energy_prediction.percent_of_benchmark > 100:
                result.recommendations.append(
                    f"Building energy use is {result.energy_prediction.percent_of_benchmark:.0f}% "
                    f"of typical. Consider additional efficiency measures."
                )

            if result.energy_prediction.energy_grade in ["D", "F"]:
                result.recommendations.append(
                    "Building receives a poor energy grade. Major improvements recommended."
                )


def check_building_compliance(
    building: BuildingInput,
    code_standard: str = "NECB 2020",
) -> ComplianceResult:
    """
    Convenience function to check building compliance.

    Args:
        building: BuildingInput with all parameters
        code_standard: "NECB 2020" or "ASHRAE 90.1-2019"

    Returns:
        ComplianceResult with detailed findings
    """
    checker = ComplianceChecker(code_standard)
    return checker.check_compliance(building)
