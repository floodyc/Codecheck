'use client';

import { useState, useEffect } from 'react';
import api, { BuildingInput, ComplianceResult, Province, BuildingType, ClimateData } from '@/lib/api';

// Province data (embedded for offline functionality)
const PROVINCES: Province[] = [
  { code: 'BC', name: 'British Columbia', cities: ['Vancouver', 'Victoria', 'Kelowna', 'Prince George'], climate_zones: ['5', '7A', '8'] },
  { code: 'AB', name: 'Alberta', cities: ['Calgary', 'Edmonton', 'Red Deer', 'Lethbridge'], climate_zones: ['6', '7A', '7B'] },
  { code: 'SK', name: 'Saskatchewan', cities: ['Regina', 'Saskatoon', 'Prince Albert'], climate_zones: ['6', '7A', '7B'] },
  { code: 'MB', name: 'Manitoba', cities: ['Winnipeg', 'Brandon', 'Thompson'], climate_zones: ['7A', '8'] },
  { code: 'ON', name: 'Ontario', cities: ['Toronto', 'Ottawa', 'Hamilton', 'London', 'Windsor'], climate_zones: ['5', '6', '7A'] },
  { code: 'QC', name: 'Quebec', cities: ['Montreal', 'Quebec City', 'Sherbrooke', 'Chicoutimi'], climate_zones: ['6', '7A', '8'] },
  { code: 'NB', name: 'New Brunswick', cities: ['Saint John', 'Fredericton', 'Moncton'], climate_zones: ['6'] },
  { code: 'NS', name: 'Nova Scotia', cities: ['Halifax', 'Sydney', 'Yarmouth'], climate_zones: ['5', '6'] },
  { code: 'PE', name: 'Prince Edward Island', cities: ['Charlottetown', 'Summerside'], climate_zones: ['6'] },
  { code: 'NL', name: 'Newfoundland and Labrador', cities: ["St. John's", 'Corner Brook', 'Labrador City'], climate_zones: ['6', '7B', '8'] },
  { code: 'YT', name: 'Yukon', cities: ['Whitehorse', 'Dawson City'], climate_zones: ['7B', '8'] },
  { code: 'NT', name: 'Northwest Territories', cities: ['Yellowknife', 'Inuvik'], climate_zones: ['8'] },
  { code: 'NU', name: 'Nunavut', cities: ['Iqaluit', 'Rankin Inlet'], climate_zones: ['8'] },
];

const BUILDING_TYPES: BuildingType[] = [
  { id: 'office', name: 'Office', description: 'Commercial office building', defaults: { occupancy_density: 0.05, equipment_power_density: 11, operating_hours_per_week: 55, weekend_operation: false } },
  { id: 'retail', name: 'Retail', description: 'Retail store', defaults: { occupancy_density: 0.07, equipment_power_density: 8, operating_hours_per_week: 65, weekend_operation: true } },
  { id: 'school', name: 'School', description: 'Educational facility', defaults: { occupancy_density: 0.10, equipment_power_density: 6, operating_hours_per_week: 45, weekend_operation: false } },
  { id: 'warehouse', name: 'Warehouse', description: 'Storage facility', defaults: { occupancy_density: 0.01, equipment_power_density: 3, operating_hours_per_week: 60, weekend_operation: true } },
  { id: 'hotel', name: 'Hotel', description: 'Hospitality', defaults: { occupancy_density: 0.03, equipment_power_density: 8, operating_hours_per_week: 168, weekend_operation: true } },
  { id: 'healthcare', name: 'Healthcare', description: 'Medical facility', defaults: { occupancy_density: 0.06, equipment_power_density: 15, operating_hours_per_week: 55, weekend_operation: false } },
  { id: 'restaurant', name: 'Restaurant', description: 'Food service', defaults: { occupancy_density: 0.15, equipment_power_density: 20, operating_hours_per_week: 70, weekend_operation: true } },
  { id: 'multifamily', name: 'Multifamily', description: 'Apartment building', defaults: { occupancy_density: 0.04, equipment_power_density: 5, operating_hours_per_week: 168, weekend_operation: true } },
];

const HEATING_SYSTEMS = [
  { id: 'gas_boiler', name: 'Gas Boiler', typical_efficiency: 0.85 },
  { id: 'gas_furnace', name: 'Gas Furnace', typical_efficiency: 0.92 },
  { id: 'electric', name: 'Electric Resistance', typical_efficiency: 1.0 },
  { id: 'heat_pump', name: 'Heat Pump', typical_efficiency: 3.5 },
];

const COOLING_SYSTEMS = [
  { id: 'chiller', name: 'Chiller', typical_efficiency: 5.5 },
  { id: 'dx', name: 'DX / Package Unit', typical_efficiency: 3.5 },
  { id: 'none', name: 'No Mechanical Cooling', typical_efficiency: 0 },
];

const VENTILATION_TYPES = [
  { id: 'cav', name: 'Constant Air Volume (CAV)' },
  { id: 'vav', name: 'Variable Air Volume (VAV)' },
  { id: 'doas', name: 'Dedicated Outdoor Air (DOAS)' },
];

export default function HomePage() {
  const [step, setStep] = useState(1);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ComplianceResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [cities, setCities] = useState<string[]>([]);

  // Form state
  const [formData, setFormData] = useState<Partial<BuildingInput>>({
    building_type: 'office',
    floor_area_m2: 5000,
    num_floors: 3,
    year_built: 2024,
    province: 'ON',
    city: 'Toronto',
    wall_r_value: 4.0,
    roof_r_value: 6.0,
    window_u_value: 1.6,
    window_shgc: 0.35,
    window_to_wall_ratio: 0.35,
    infiltration_ach: 0.20,
    heating_system: 'gas_boiler',
    cooling_system: 'dx',
    ventilation_type: 'vav',
    has_energy_recovery: false,
    heating_efficiency: 0.85,
    cooling_efficiency: 3.5,
    lighting_power_density: 9.0,
    equipment_power_density: 11.0,
    occupancy_density: 0.05,
    operating_hours_per_week: 55,
    weekend_operation: false,
    has_solar_pv: false,
    pv_capacity_kw: 0,
    has_demand_control_ventilation: false,
    has_daylighting_controls: false,
    code_standard: 'NECB 2020',
  });

  // Update cities when province changes
  useEffect(() => {
    const province = PROVINCES.find(p => p.code === formData.province);
    if (province) {
      setCities(province.cities);
      if (!province.cities.includes(formData.city || '')) {
        setFormData(prev => ({ ...prev, city: province.cities[0] }));
      }
    }
  }, [formData.province]);

  // Update defaults when building type changes
  useEffect(() => {
    const buildingType = BUILDING_TYPES.find(b => b.id === formData.building_type);
    if (buildingType) {
      setFormData(prev => ({
        ...prev,
        occupancy_density: buildingType.defaults.occupancy_density,
        equipment_power_density: buildingType.defaults.equipment_power_density,
        operating_hours_per_week: buildingType.defaults.operating_hours_per_week,
        weekend_operation: buildingType.defaults.weekend_operation,
      }));
    }
  }, [formData.building_type]);

  const updateField = (field: keyof BuildingInput, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }));
  };

  const handleSubmit = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await api.checkCompliance(formData as BuildingInput);
      setResult(response.data);
      setStep(4);
    } catch (err: any) {
      setError(err.message || 'Failed to check compliance');
    } finally {
      setLoading(false);
    }
  };

  const getComplianceLevelColor = (level: string) => {
    switch (level) {
      case 'high': return 'text-primary-600 bg-primary-50';
      case 'medium': return 'text-amber-600 bg-amber-50';
      case 'low': return 'text-orange-600 bg-orange-50';
      case 'unlikely': return 'text-red-600 bg-red-50';
      default: return 'text-neutral-600 bg-neutral-50';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'compliant': return 'text-primary-700 bg-primary-100';
      case 'marginal': return 'text-amber-700 bg-amber-100';
      case 'non_compliant': return 'text-red-700 bg-red-100';
      default: return 'text-neutral-700 bg-neutral-100';
    }
  };

  const getGradeColor = (grade: string) => {
    switch (grade) {
      case 'A': return 'text-primary-700 bg-primary-100 border-primary-300';
      case 'B': return 'text-teal-700 bg-teal-100 border-teal-300';
      case 'C': return 'text-amber-700 bg-amber-100 border-amber-300';
      case 'D': return 'text-orange-700 bg-orange-100 border-orange-300';
      case 'F': return 'text-red-700 bg-red-100 border-red-300';
      default: return 'text-neutral-700 bg-neutral-100 border-neutral-300';
    }
  };

  return (
    <div className="min-h-screen">
      {/* Header */}
      <header className="bg-white border-b border-neutral-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 bg-gradient-to-br from-primary-500 to-accent-500 rounded-lg flex items-center justify-center">
                <svg className="w-6 h-6 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
              <div>
                <h1 className="text-xl font-bold text-neutral-900">CodeCheck</h1>
                <p className="text-xs text-neutral-500">Building Energy Compliance</p>
              </div>
            </div>
            <div className="flex items-center gap-4">
              <span className="text-sm text-neutral-500">NECB 2020 & ASHRAE 90.1</span>
            </div>
          </div>
        </div>
      </header>

      {/* Progress Steps */}
      {step < 4 && (
        <div className="bg-white border-b border-neutral-200">
          <div className="max-w-4xl mx-auto px-4 py-4">
            <div className="flex items-center justify-between">
              {['Building Info', 'Envelope', 'Systems'].map((label, idx) => (
                <div key={idx} className="flex items-center">
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center text-sm font-medium ${
                    step > idx + 1 ? 'bg-primary-500 text-white' :
                    step === idx + 1 ? 'bg-primary-500 text-white' :
                    'bg-neutral-200 text-neutral-500'
                  }`}>
                    {step > idx + 1 ? '✓' : idx + 1}
                  </div>
                  <span className={`ml-2 text-sm ${step === idx + 1 ? 'text-neutral-900 font-medium' : 'text-neutral-500'}`}>
                    {label}
                  </span>
                  {idx < 2 && (
                    <div className={`w-24 h-0.5 mx-4 ${step > idx + 1 ? 'bg-primary-500' : 'bg-neutral-200'}`} />
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Main Content */}
      <main className="max-w-4xl mx-auto px-4 py-8">
        {error && (
          <div className="mb-6 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
            {error}
          </div>
        )}

        {/* Step 1: Building Info */}
        {step === 1 && (
          <div className="animate-fade-in">
            <div className="card">
              <h2 className="card-header">Building Information</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="label">Building Type</label>
                  <select
                    className="select-field"
                    value={formData.building_type}
                    onChange={(e) => updateField('building_type', e.target.value)}
                  >
                    {BUILDING_TYPES.map(type => (
                      <option key={type.id} value={type.id}>{type.name}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="label">Floor Area (m²)</label>
                  <input
                    type="number"
                    className="input-field"
                    value={formData.floor_area_m2}
                    onChange={(e) => updateField('floor_area_m2', parseFloat(e.target.value))}
                    min={100}
                  />
                </div>

                <div>
                  <label className="label">Number of Floors</label>
                  <input
                    type="number"
                    className="input-field"
                    value={formData.num_floors}
                    onChange={(e) => updateField('num_floors', parseInt(e.target.value))}
                    min={1}
                    max={100}
                  />
                </div>

                <div>
                  <label className="label">Year Built</label>
                  <input
                    type="number"
                    className="input-field"
                    value={formData.year_built}
                    onChange={(e) => updateField('year_built', parseInt(e.target.value))}
                    min={1900}
                    max={2030}
                  />
                </div>

                <div>
                  <label className="label">Province</label>
                  <select
                    className="select-field"
                    value={formData.province}
                    onChange={(e) => updateField('province', e.target.value)}
                  >
                    {PROVINCES.map(p => (
                      <option key={p.code} value={p.code}>{p.name}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="label">City</label>
                  <select
                    className="select-field"
                    value={formData.city}
                    onChange={(e) => updateField('city', e.target.value)}
                  >
                    {cities.map(city => (
                      <option key={city} value={city}>{city}</option>
                    ))}
                  </select>
                </div>

                <div className="md:col-span-2">
                  <label className="label">Code Standard</label>
                  <div className="flex gap-4">
                    <label className="flex items-center gap-2 cursor-pointer">
                      <input
                        type="radio"
                        name="code_standard"
                        value="NECB 2020"
                        checked={formData.code_standard === 'NECB 2020'}
                        onChange={(e) => updateField('code_standard', e.target.value)}
                        className="w-4 h-4 text-primary-600"
                      />
                      <span className="text-sm">NECB 2020</span>
                    </label>
                    <label className="flex items-center gap-2 cursor-pointer">
                      <input
                        type="radio"
                        name="code_standard"
                        value="ASHRAE 90.1-2019"
                        checked={formData.code_standard === 'ASHRAE 90.1-2019'}
                        onChange={(e) => updateField('code_standard', e.target.value)}
                        className="w-4 h-4 text-primary-600"
                      />
                      <span className="text-sm">ASHRAE 90.1-2019</span>
                    </label>
                  </div>
                </div>
              </div>
            </div>

            <div className="mt-6 flex justify-end">
              <button className="btn-primary" onClick={() => setStep(2)}>
                Next: Envelope →
              </button>
            </div>
          </div>
        )}

        {/* Step 2: Envelope */}
        {step === 2 && (
          <div className="animate-fade-in">
            <div className="card">
              <h2 className="card-header">Building Envelope</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="label">Wall R-Value (m²·K/W)</label>
                  <input
                    type="number"
                    className="input-field"
                    value={formData.wall_r_value}
                    onChange={(e) => updateField('wall_r_value', parseFloat(e.target.value))}
                    step={0.1}
                    min={0.5}
                  />
                  <p className="text-xs text-neutral-500 mt-1">Typical: 3.0-5.0</p>
                </div>

                <div>
                  <label className="label">Roof R-Value (m²·K/W)</label>
                  <input
                    type="number"
                    className="input-field"
                    value={formData.roof_r_value}
                    onChange={(e) => updateField('roof_r_value', parseFloat(e.target.value))}
                    step={0.1}
                    min={0.5}
                  />
                  <p className="text-xs text-neutral-500 mt-1">Typical: 5.0-8.0</p>
                </div>

                <div>
                  <label className="label">Window U-Value (W/m²·K)</label>
                  <input
                    type="number"
                    className="input-field"
                    value={formData.window_u_value}
                    onChange={(e) => updateField('window_u_value', parseFloat(e.target.value))}
                    step={0.1}
                    min={0.5}
                    max={6}
                  />
                  <p className="text-xs text-neutral-500 mt-1">Lower is better. Typical: 1.4-2.2</p>
                </div>

                <div>
                  <label className="label">Window SHGC</label>
                  <input
                    type="number"
                    className="input-field"
                    value={formData.window_shgc}
                    onChange={(e) => updateField('window_shgc', parseFloat(e.target.value))}
                    step={0.01}
                    min={0.1}
                    max={0.9}
                  />
                  <p className="text-xs text-neutral-500 mt-1">Solar Heat Gain Coefficient (0-1)</p>
                </div>

                <div>
                  <label className="label">Window-to-Wall Ratio (%)</label>
                  <input
                    type="number"
                    className="input-field"
                    value={(formData.window_to_wall_ratio || 0) * 100}
                    onChange={(e) => updateField('window_to_wall_ratio', parseFloat(e.target.value) / 100)}
                    step={1}
                    min={5}
                    max={80}
                  />
                  <p className="text-xs text-neutral-500 mt-1">Max allowed: 40%</p>
                </div>

                <div>
                  <label className="label">Air Infiltration (ACH @ 75Pa)</label>
                  <input
                    type="number"
                    className="input-field"
                    value={formData.infiltration_ach}
                    onChange={(e) => updateField('infiltration_ach', parseFloat(e.target.value))}
                    step={0.05}
                    min={0.05}
                    max={2}
                  />
                  <p className="text-xs text-neutral-500 mt-1">Target: {"<"}0.25 ACH</p>
                </div>
              </div>
            </div>

            <div className="mt-6 flex justify-between">
              <button className="btn-secondary" onClick={() => setStep(1)}>
                ← Back
              </button>
              <button className="btn-primary" onClick={() => setStep(3)}>
                Next: Systems →
              </button>
            </div>
          </div>
        )}

        {/* Step 3: Systems */}
        {step === 3 && (
          <div className="animate-fade-in">
            <div className="card mb-6">
              <h2 className="card-header">HVAC Systems</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="label">Heating System</label>
                  <select
                    className="select-field"
                    value={formData.heating_system}
                    onChange={(e) => {
                      const system = HEATING_SYSTEMS.find(s => s.id === e.target.value);
                      updateField('heating_system', e.target.value);
                      if (system) updateField('heating_efficiency', system.typical_efficiency);
                    }}
                  >
                    {HEATING_SYSTEMS.map(s => (
                      <option key={s.id} value={s.id}>{s.name}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="label">Heating Efficiency</label>
                  <input
                    type="number"
                    className="input-field"
                    value={formData.heating_efficiency}
                    onChange={(e) => updateField('heating_efficiency', parseFloat(e.target.value))}
                    step={0.01}
                    min={0.5}
                    max={5}
                  />
                  <p className="text-xs text-neutral-500 mt-1">
                    {formData.heating_system === 'heat_pump' ? 'COP' : 'AFUE/Et'}
                  </p>
                </div>

                <div>
                  <label className="label">Cooling System</label>
                  <select
                    className="select-field"
                    value={formData.cooling_system}
                    onChange={(e) => {
                      const system = COOLING_SYSTEMS.find(s => s.id === e.target.value);
                      updateField('cooling_system', e.target.value);
                      if (system) updateField('cooling_efficiency', system.typical_efficiency);
                    }}
                  >
                    {COOLING_SYSTEMS.map(s => (
                      <option key={s.id} value={s.id}>{s.name}</option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="label">Cooling Efficiency (COP)</label>
                  <input
                    type="number"
                    className="input-field"
                    value={formData.cooling_efficiency}
                    onChange={(e) => updateField('cooling_efficiency', parseFloat(e.target.value))}
                    step={0.1}
                    min={0}
                    max={10}
                    disabled={formData.cooling_system === 'none'}
                  />
                </div>

                <div>
                  <label className="label">Ventilation Type</label>
                  <select
                    className="select-field"
                    value={formData.ventilation_type}
                    onChange={(e) => updateField('ventilation_type', e.target.value)}
                  >
                    {VENTILATION_TYPES.map(v => (
                      <option key={v.id} value={v.id}>{v.name}</option>
                    ))}
                  </select>
                </div>

                <div className="flex items-center gap-6 pt-6">
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={formData.has_energy_recovery}
                      onChange={(e) => updateField('has_energy_recovery', e.target.checked)}
                      className="w-4 h-4 text-primary-600 rounded"
                    />
                    <span className="text-sm">Energy Recovery</span>
                  </label>
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={formData.has_demand_control_ventilation}
                      onChange={(e) => updateField('has_demand_control_ventilation', e.target.checked)}
                      className="w-4 h-4 text-primary-600 rounded"
                    />
                    <span className="text-sm">DCV</span>
                  </label>
                </div>
              </div>
            </div>

            <div className="card">
              <h2 className="card-header">Lighting & Equipment</h2>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="label">Lighting Power Density (W/m²)</label>
                  <input
                    type="number"
                    className="input-field"
                    value={formData.lighting_power_density}
                    onChange={(e) => updateField('lighting_power_density', parseFloat(e.target.value))}
                    step={0.5}
                    min={1}
                    max={30}
                  />
                  <p className="text-xs text-neutral-500 mt-1">NECB Office limit: 9.7 W/m²</p>
                </div>

                <div>
                  <label className="label">Equipment Power Density (W/m²)</label>
                  <input
                    type="number"
                    className="input-field"
                    value={formData.equipment_power_density}
                    onChange={(e) => updateField('equipment_power_density', parseFloat(e.target.value))}
                    step={1}
                    min={0}
                    max={50}
                  />
                </div>

                <div>
                  <label className="label">Operating Hours/Week</label>
                  <input
                    type="number"
                    className="input-field"
                    value={formData.operating_hours_per_week}
                    onChange={(e) => updateField('operating_hours_per_week', parseFloat(e.target.value))}
                    min={10}
                    max={168}
                  />
                </div>

                <div className="flex items-center gap-6 pt-6">
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={formData.has_daylighting_controls}
                      onChange={(e) => updateField('has_daylighting_controls', e.target.checked)}
                      className="w-4 h-4 text-primary-600 rounded"
                    />
                    <span className="text-sm">Daylighting Controls</span>
                  </label>
                  <label className="flex items-center gap-2 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={formData.weekend_operation}
                      onChange={(e) => updateField('weekend_operation', e.target.checked)}
                      className="w-4 h-4 text-primary-600 rounded"
                    />
                    <span className="text-sm">Weekend Operation</span>
                  </label>
                </div>
              </div>
            </div>

            <div className="mt-6 flex justify-between">
              <button className="btn-secondary" onClick={() => setStep(2)}>
                ← Back
              </button>
              <button
                className="btn-primary flex items-center gap-2"
                onClick={handleSubmit}
                disabled={loading}
              >
                {loading ? (
                  <>
                    <div className="loader" />
                    Checking Compliance...
                  </>
                ) : (
                  'Check Compliance →'
                )}
              </button>
            </div>
          </div>
        )}

        {/* Step 4: Results */}
        {step === 4 && result && (
          <div className="animate-slide-up space-y-6">
            {/* Overall Score */}
            <div className="card bg-gradient-to-br from-white to-neutral-50">
              <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
                <div>
                  <h2 className="text-2xl font-bold text-neutral-900 mb-2">Compliance Results</h2>
                  <p className="text-neutral-600">
                    {result.building_info.building_type} in {result.building_info.city}, {result.building_info.province}
                    <span className="text-neutral-400 mx-2">|</span>
                    Climate Zone {result.building_info.climate_zone}
                    <span className="text-neutral-400 mx-2">|</span>
                    {result.building_info.code_standard}
                  </p>
                </div>
                <div className="text-center">
                  <div className={`inline-flex items-center justify-center w-24 h-24 rounded-full ${getComplianceLevelColor(result.overall.compliance_level)}`}>
                    <div>
                      <div className="text-3xl font-bold">{result.overall.compliance_probability}%</div>
                      <div className="text-xs uppercase tracking-wide">Probability</div>
                    </div>
                  </div>
                </div>
              </div>

              <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
                <div className="metric-card">
                  <div className="metric-value text-primary-600">{result.overall.passed_checks}</div>
                  <div className="metric-label">Passed</div>
                </div>
                <div className="metric-card">
                  <div className="metric-value text-amber-600">{result.overall.marginal_checks}</div>
                  <div className="metric-label">Marginal</div>
                </div>
                <div className="metric-card">
                  <div className="metric-value text-red-600">{result.overall.failed_checks}</div>
                  <div className="metric-label">Failed</div>
                </div>
                <div className="metric-card">
                  <div className="metric-value">{result.overall.total_checks}</div>
                  <div className="metric-label">Total Checks</div>
                </div>
              </div>
            </div>

            {/* Energy Prediction */}
            {result.energy_prediction && (
              <div className="card">
                <h3 className="card-header flex items-center justify-between">
                  <span>Energy Performance</span>
                  <span className={`px-3 py-1 rounded-full text-lg font-bold border-2 ${getGradeColor(result.energy_prediction.benchmark_comparison.energy_grade)}`}>
                    Grade {result.energy_prediction.benchmark_comparison.energy_grade}
                  </span>
                </h3>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
                  <div className="metric-card">
                    <div className="metric-value">{result.energy_prediction.total_eui_kwh_m2}</div>
                    <div className="metric-label">Predicted EUI (kWh/m²/yr)</div>
                  </div>
                  <div className="metric-card">
                    <div className="metric-value">{result.energy_prediction.benchmark_comparison.benchmark_eui}</div>
                    <div className="metric-label">Benchmark EUI</div>
                  </div>
                  <div className="metric-card">
                    <div className="metric-value">{result.energy_prediction.carbon_intensity_kg_m2}</div>
                    <div className="metric-label">Carbon (kg CO₂/m²/yr)</div>
                  </div>
                </div>

                <div className="space-y-3">
                  <h4 className="text-sm font-medium text-neutral-700">Energy Breakdown</h4>
                  {Object.entries(result.energy_prediction.breakdown).map(([key, value]) => (
                    <div key={key} className="flex items-center gap-3">
                      <div className="w-24 text-sm text-neutral-600 capitalize">{key.replace('_', ' ')}</div>
                      <div className="flex-1">
                        <div className="progress-bar">
                          <div
                            className="progress-fill bg-primary-500"
                            style={{ width: `${Math.min((value / result.energy_prediction!.total_eui_kwh_m2) * 100, 100)}%` }}
                          />
                        </div>
                      </div>
                      <div className="w-20 text-sm text-right text-neutral-700">{value} kWh/m²</div>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Category Results */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {Object.entries(result.categories).map(([category, data]) => (
                <div key={category} className="card">
                  <h3 className="card-header flex items-center justify-between capitalize">
                    <span>{category.replace('_', ' ')}</span>
                    <span className={`compliance-badge ${getStatusColor(data.status)}`}>
                      {data.score.toFixed(0)}%
                    </span>
                  </h3>
                  <div className="space-y-3">
                    {data.checks.map((check, idx) => (
                      <div key={idx} className="flex items-center justify-between py-2 border-b border-neutral-100 last:border-0">
                        <div>
                          <div className="text-sm font-medium text-neutral-800">{check.component}</div>
                          <div className="text-xs text-neutral-500">
                            {check.value} {check.unit} (req: {check.requirement})
                          </div>
                        </div>
                        <span className={`px-2 py-0.5 rounded text-xs font-medium ${getStatusColor(check.status)}`}>
                          {check.status === 'compliant' ? '✓' : check.status === 'marginal' ? '~' : '✗'}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>

            {/* Recommendations */}
            {(result.critical_issues.length > 0 || result.recommendations.length > 0) && (
              <div className="card">
                <h3 className="card-header">Recommendations</h3>

                {result.critical_issues.length > 0 && (
                  <div className="mb-4">
                    <h4 className="text-sm font-medium text-red-700 mb-2">Critical Issues</h4>
                    <ul className="space-y-2">
                      {result.critical_issues.map((issue, idx) => (
                        <li key={idx} className="flex items-start gap-2 text-sm text-red-700 bg-red-50 p-3 rounded-lg">
                          <span className="text-red-500 mt-0.5">⚠</span>
                          {issue}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {result.recommendations.length > 0 && (
                  <div>
                    <h4 className="text-sm font-medium text-neutral-700 mb-2">Improvement Suggestions</h4>
                    <ul className="space-y-2">
                      {result.recommendations.map((rec, idx) => (
                        <li key={idx} className="flex items-start gap-2 text-sm text-neutral-700 bg-neutral-50 p-3 rounded-lg">
                          <span className="text-primary-500 mt-0.5">→</span>
                          {rec}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </div>
            )}

            {/* Actions */}
            <div className="flex justify-between">
              <button className="btn-secondary" onClick={() => { setStep(1); setResult(null); }}>
                ← New Check
              </button>
              <button className="btn-primary" onClick={() => window.print()}>
                Print Report
              </button>
            </div>
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="bg-white border-t border-neutral-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <div className="flex flex-col md:flex-row justify-between items-center gap-4">
            <div className="text-sm text-neutral-500">
              CodeCheck Building Energy Compliance Checker
            </div>
            <div className="text-sm text-neutral-500">
              Standards: NECB 2020, ASHRAE 90.1-2019
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}
