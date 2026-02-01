/**
 * CodeCheck API Client
 *
 * Handles all communication with the backend compliance API.
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export interface BuildingInput {
  building_type: string;
  floor_area_m2: number;
  num_floors: number;
  year_built: number;
  province: string;
  city?: string;
  wall_r_value: number;
  roof_r_value: number;
  window_u_value: number;
  window_shgc: number;
  window_to_wall_ratio: number;
  infiltration_ach: number;
  heating_system: string;
  cooling_system: string;
  ventilation_type: string;
  has_energy_recovery: boolean;
  heating_efficiency: number;
  cooling_efficiency: number;
  lighting_power_density: number;
  equipment_power_density: number;
  occupancy_density: number;
  operating_hours_per_week: number;
  weekend_operation: boolean;
  has_solar_pv: boolean;
  pv_capacity_kw: number;
  has_demand_control_ventilation: boolean;
  has_daylighting_controls: boolean;
  code_standard: string;
}

export interface ComplianceCheck {
  component: string;
  description: string;
  value: number;
  requirement: number;
  unit: string;
  status: 'compliant' | 'marginal' | 'non_compliant';
  margin: number;
  margin_percent: number;
  recommendation?: string;
}

export interface CategoryResult {
  score: number;
  status: string;
  checks: ComplianceCheck[];
}

export interface EnergyPrediction {
  total_eui_kwh_m2: number;
  total_eui_ekwh_m2: number;
  total_eui_gj_m2: number;
  breakdown: {
    heating: number;
    cooling: number;
    lighting: number;
    equipment: number;
    ventilation: number;
    domestic_hot_water: number;
  };
  peak_demands: {
    heating_w_m2: number;
    cooling_w_m2: number;
  };
  carbon_intensity_kg_m2: number;
  benchmark_comparison: {
    benchmark_eui: number;
    percent_of_benchmark: number;
    energy_grade: string;
  };
  confidence: {
    eui_low: number;
    eui_high: number;
    confidence_level: number;
  };
}

export interface ComplianceResult {
  building_info: {
    building_type: string;
    province: string;
    city: string;
    climate_zone: string;
    code_standard: string;
  };
  overall: {
    score: number;
    compliance_probability: number;
    compliance_level: 'high' | 'medium' | 'low' | 'unlikely';
    total_checks: number;
    passed_checks: number;
    failed_checks: number;
    marginal_checks: number;
  };
  categories: {
    envelope: CategoryResult;
    lighting: CategoryResult;
    hvac: CategoryResult;
    service_water: CategoryResult;
  };
  energy_prediction: EnergyPrediction | null;
  recommendations: string[];
  critical_issues: string[];
}

export interface Province {
  code: string;
  name: string;
  cities: string[];
  climate_zones: string[];
}

export interface BuildingType {
  id: string;
  name: string;
  description: string;
  defaults: {
    occupancy_density: number;
    equipment_power_density: number;
    operating_hours_per_week: number;
    weekend_operation: boolean;
  };
}

export interface ClimateData {
  province: string;
  province_code: string;
  city: string;
  necb_zone: string;
  ashrae_zone: string;
  hdd_18: number;
  cdd_10: number;
  winter_design_temp: number;
  summer_design_temp: number;
}

class APIClient {
  private baseUrl: string;

  constructor() {
    this.baseUrl = API_URL;
  }

  private async request<T>(endpoint: string, options?: RequestInit): Promise<T> {
    const response = await fetch(`${this.baseUrl}${endpoint}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Request failed' }));
      throw new Error(error.detail || `HTTP ${response.status}`);
    }

    return response.json();
  }

  // Compliance endpoints
  async checkCompliance(building: BuildingInput): Promise<{ success: boolean; data: ComplianceResult; message: string }> {
    return this.request('/api/v1/compliance/check', {
      method: 'POST',
      body: JSON.stringify(building),
    });
  }

  async predictEnergy(building: BuildingInput): Promise<{ success: boolean; data: EnergyPrediction }> {
    return this.request('/api/v1/compliance/energy-prediction', {
      method: 'POST',
      body: JSON.stringify(building),
    });
  }

  async quickCheck(params: {
    province: string;
    building_type?: string;
    floor_area?: number;
    wall_r?: number;
    roof_r?: number;
    window_u?: number;
    window_shgc?: number;
    wwr?: number;
    lpd?: number;
  }): Promise<{
    compliance_probability: number;
    compliance_level: string;
    overall_score: number;
    climate_zone: string;
    critical_issues_count: number;
  }> {
    const queryParams = new URLSearchParams();
    Object.entries(params).forEach(([key, value]) => {
      if (value !== undefined) {
        queryParams.append(key, String(value));
      }
    });
    return this.request(`/api/v1/compliance/quick-check?${queryParams}`);
  }

  // Reference data endpoints
  async getProvinces(): Promise<Province[]> {
    return this.request('/api/v1/reference/provinces');
  }

  async getCities(provinceCode: string): Promise<{ province: string; cities: string[] }> {
    return this.request(`/api/v1/reference/provinces/${provinceCode}/cities`);
  }

  async getClimate(provinceCode: string, city?: string): Promise<ClimateData> {
    const endpoint = city
      ? `/api/v1/reference/provinces/${provinceCode}/climate?city=${encodeURIComponent(city)}`
      : `/api/v1/reference/provinces/${provinceCode}/climate`;
    return this.request(endpoint);
  }

  async getBuildingTypes(): Promise<BuildingType[]> {
    return this.request('/api/v1/reference/building-types');
  }

  async getHVACSystems(): Promise<{
    heating: Array<{ id: string; name: string; typical_efficiency: number; unit: string }>;
    cooling: Array<{ id: string; name: string; typical_efficiency: number; unit: string }>;
    ventilation: Array<{ id: string; name: string; description: string }>;
  }> {
    return this.request('/api/v1/reference/hvac-systems');
  }

  async getNECBRequirements(climateZone: string): Promise<{
    climate_zone: string;
    code: string;
    envelope: Record<string, number>;
  }> {
    return this.request(`/api/v1/reference/requirements/necb/${climateZone}`);
  }

  async getLightingLPD(code: string = 'NECB 2020'): Promise<{
    code: string;
    unit: string;
    space_types: Record<string, { lpd_w_m2: number; description: string }>;
  }> {
    return this.request(`/api/v1/reference/lighting-lpd?code=${encodeURIComponent(code)}`);
  }

  async getTypicalValues(buildingType: string, province: string): Promise<{
    building_type: string;
    province: string;
    climate_zone: string;
    typical_values: Record<string, number>;
    code_minimum: Record<string, number>;
  }> {
    return this.request(`/api/v1/reference/typical-values/${buildingType}?province=${province}`);
  }

  async getBenchmarks(buildingType: string, floorArea: number = 5000): Promise<{
    building_type: string;
    benchmarks: { median: number; good: number; excellent: number };
  }> {
    return this.request(`/api/v1/reference/benchmarks/${buildingType}?floor_area=${floorArea}`);
  }
}

export const api = new APIClient();
export default api;
