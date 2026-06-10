"use strict";

const core = window.SpaceFarmCore;
if (!core) throw new Error("SpaceFarmCore nao foi carregado.");

const INTEGRATED_DATASET_PATHS = [
  "data/spacefarm_dataset_lunar_plant_integrado.json",
  "../../data/integrated_dataset/spacefarm_dataset_lunar_plant_integrado.json",
];

const INTEGRATED_GROUPS = {
  earth: "EARTH_CONTROL_1G",
  iss: "ISS_MICROGRAVITY_ARABIDOPSIS_REFERENCE",
  moon: "LUNAR_HABITAT_0_165G_INTEGRATED",
};

const environments = {
  moon: {
    name: "Lua",
    sector: "Polo Sul",
    className: "moon",
    gravity: "0.165 g",
    temperature: "−173 / 127 °C",
    radiation: "1.30 mSv/d",
    pressure: "Quase vácuo",
    resources: "Gelo / regolito",
    telemetryBias: { temp: 0, humidity: 0, light: 0, water: 0 },
    regions: [
      { name: "Shackleton Rim", x: 62, y: 67, light: "82%", water: "Alto", risk: "Baixo" },
      { name: "Malapert Massif", x: 35, y: 57, light: "76%", water: "Médio", risk: "Baixo" },
      { name: "Cabeus Crater", x: 49, y: 76, light: "12%", water: "Alto", risk: "Médio" },
    ],
  },
  mars: {
    name: "Marte",
    sector: "Arcadia Planitia",
    className: "mars",
    gravity: "0.379 g",
    temperature: "−125 / 20 °C",
    radiation: "0.67 mSv/d",
    pressure: "6.1 mbar",
    resources: "Gelo / CO₂",
    telemetryBias: { temp: -0.7, humidity: -2.4, light: 1.2, water: -4 },
    regions: [
      { name: "Arcadia Planitia", x: 42, y: 36, light: "68%", water: "Alto", risk: "Médio" },
      { name: "Valles Marineris", x: 57, y: 57, light: "74%", water: "Baixo", risk: "Alto" },
      { name: "Utopia Planitia", x: 69, y: 31, light: "61%", water: "Médio", risk: "Médio" },
    ],
  },
  iss: {
    name: "Estação Espacial",
    sector: "Órbita baixa",
    className: "iss",
    gravity: "Microgravidade",
    temperature: "18 / 27 °C",
    radiation: "0.50 mSv/d",
    pressure: "1013 hPa",
    resources: "Recirculação",
    telemetryBias: { temp: 0.4, humidity: 1.8, light: -0.5, water: 3 },
    regions: [
      { name: "Módulo Columbus", x: 48, y: 49, light: "92%", water: "Alto", risk: "Baixo" },
      { name: "Node 3 Tranquility", x: 67, y: 55, light: "80%", water: "Alto", risk: "Baixo" },
      { name: "Kibo Laboratory", x: 30, y: 44, light: "87%", water: "Médio", risk: "Baixo" },
    ],
  },
  europa: {
    name: "Europa",
    sector: "Conamara Chaos",
    className: "europa",
    gravity: "0.134 g",
    temperature: "−223 / −148 °C",
    radiation: "Extrema",
    pressure: "Quase vácuo",
    resources: "Gelo abundante",
    telemetryBias: { temp: -1.1, humidity: -1.2, light: -2.1, water: 4 },
    regions: [
      { name: "Conamara Chaos", x: 57, y: 48, light: "22%", water: "Muito alto", risk: "Alto" },
      { name: "Thera Macula", x: 35, y: 62, light: "18%", water: "Muito alto", risk: "Alto" },
      { name: "Pwyll Crater", x: 68, y: 69, light: "25%", water: "Alto", risk: "Crítico" },
    ],
  },
  gateway: {
    name: "Lunar Gateway",
    sector: "Órbita NRHO",
    className: "gateway",
    gravity: "Microgravidade",
    temperature: "18 / 26 °C",
    radiation: "1.10 mSv/d",
    pressure: "1013 hPa",
    resources: "Logística orbital",
    telemetryBias: { temp: 0.2, humidity: 0.8, light: 0.5, water: -1 },
    regions: [
      { name: "HALO Module", x: 50, y: 50, light: "90%", water: "Alto", risk: "Baixo" },
      { name: "Lunar I-Hab", x: 30, y: 50, light: "84%", water: "Médio", risk: "Baixo" },
      { name: "Logistics Node", x: 70, y: 50, light: "76%", water: "Médio", risk: "Médio" },
    ],
  },
};

const crops = [
  {
    id: "lettuce",
    name: "Alface Orbital",
    shortName: "Alface",
    scientific: "Lactuca sativa",
    category: "fast",
    germination: "2–4 dias",
    cycle: 28,
    water: "0.42 L",
    temp: "20–24 °C",
    success: 94.6,
    validated: false,
    compatibility: { moon: 91, mars: 78, iss: 96, europa: 54, gateway: 93 },
    reason: "Alta eficiência em ciclos curtos e ambiente totalmente controlado.",
  },
  {
    id: "tomato",
    name: "Tomate Compacto",
    shortName: "Tomate",
    scientific: "Solanum lycopersicum",
    category: "all",
    germination: "5–8 dias",
    cycle: 84,
    water: "1.18 L",
    temp: "21–27 °C",
    success: 82.3,
    validated: false,
    compatibility: { moon: 76, mars: 68, iss: 84, europa: 38, gateway: 80 },
    reason: "Exige suporte estrutural, maior volume radicular e controle térmico rigoroso.",
  },
  {
    id: "potato",
    name: "Batata Lunar",
    shortName: "Batata",
    scientific: "Solanum tuberosum",
    category: "all",
    germination: "8–14 dias",
    cycle: 96,
    water: "0.96 L",
    temp: "16–22 °C",
    success: 86.7,
    validated: false,
    compatibility: { moon: 83, mars: 86, iss: 69, europa: 47, gateway: 71 },
    reason: "Boa densidade calórica, mas requer zona radicular profunda e aeração estável.",
  },
  {
    id: "wheat",
    name: "Trigo Anão",
    shortName: "Trigo",
    scientific: "Triticum aestivum",
    category: "all",
    germination: "3–5 dias",
    cycle: 72,
    water: "0.74 L",
    temp: "18–24 °C",
    success: 88.1,
    validated: false,
    compatibility: { moon: 87, mars: 79, iss: 88, europa: 45, gateway: 85 },
    reason: "Alta utilidade nutricional e boa integração com módulos de cultivo vertical.",
  },
  {
    id: "strawberry",
    name: "Morango Alpine",
    shortName: "Morango",
    scientific: "Fragaria vesca",
    category: "all",
    germination: "7–14 dias",
    cycle: 98,
    water: "0.68 L",
    temp: "18–24 °C",
    success: 76.9,
    validated: false,
    compatibility: { moon: 70, mars: 61, iss: 82, europa: 34, gateway: 76 },
    reason: "Benefício psicológico elevado, com maior sensibilidade a polinização e umidade.",
  },
  {
    id: "soy",
    name: "Soja BioMax",
    shortName: "Soja",
    scientific: "Glycine max",
    category: "all",
    germination: "4–7 dias",
    cycle: 92,
    water: "0.88 L",
    temp: "22–28 °C",
    success: 81.5,
    validated: false,
    compatibility: { moon: 77, mars: 72, iss: 80, europa: 39, gateway: 78 },
    reason: "Fonte de proteína relevante, com ciclo longo e alta demanda de nutrientes.",
  },
  {
    id: "microgreens",
    name: "Microverdes",
    shortName: "Microverdes",
    scientific: "Brassica spp.",
    category: "fast",
    germination: "1–3 dias",
    cycle: 14,
    water: "0.24 L",
    temp: "18–24 °C",
    success: 97.2,
    validated: false,
    compatibility: { moon: 95, mars: 88, iss: 98, europa: 62, gateway: 96 },
    reason: "Ciclo muito curto, baixo consumo hídrico e excelente retorno nutricional.",
  },
  {
    id: "arabidopsis",
    name: "Arabidopsis Col-0",
    shortName: "Arabidopsis",
    scientific: "Arabidopsis thaliana",
    category: "research",
    germination: "2–3 dias",
    cycle: 20,
    water: "Experimental",
    temp: "Habitat controlado",
    success: 68.8,
    validated: true,
    compatibility: { moon: 100, mars: 0, iss: 0, europa: 0, gateway: 0 },
    reason: "Modelo disponível somente para Lua, Col-0, Apollo 11/12/17 ou JSC-1A e dias 0–20.",
  },
];

const apollo17Protocol = {
  id: "RF_PLACAS_2026_06",
  substrate: "APOLLO_17",
  sample: "70051",
  maxDay: 20,
  maxPredictedDiameter: 7.799,
  stressIndexDay20: 47.23,
  model: {
    name: "RandomForestRegressor",
    r2: 0.7497257176,
    mae: 1.6633282597,
    rmse: 2.5968865297,
    within2mm: 68.75,
    conformal90Mm: 7.9141925891,
    conformalCoveragePct: 92.1875,
  },
  habitat: {
    temperature: [18, 28],
    airHumidity: [40, 70],
    substrateHumidity: [40, 70],
    pressure: [950, 1050],
  },
  development: [
    { day: 0, phase: "PLANTIO", predicted: null, observed: null, min: null, max: null },
    { day: 1, phase: "IMBIBICAO", predicted: null, observed: null, min: null, max: null },
    { day: 2, phase: "GERMINACAO", predicted: null, observed: null, min: null, max: null },
    { day: 3, phase: "GERMINACAO", predicted: null, observed: null, min: null, max: null },
    { day: 4, phase: "ESTABELECIMENTO", predicted: 2.082, observed: 2.093, min: 1.698, max: 2.232 },
    { day: 5, phase: "ESTABELECIMENTO", predicted: 2.77, observed: 2.777, min: 2.528, max: 2.996 },
    { day: 6, phase: "ESTABELECIMENTO", predicted: 3.179, observed: 3.2, min: 2.993, max: 3.366 },
    { day: 7, phase: "ESTABELECIMENTO", predicted: 3.495, observed: 3.505, min: 3.109, max: 4.037 },
    { day: 8, phase: "EXPANSAO_FOLIAR", predicted: 3.79, observed: 3.774, min: 3.416, max: 4.614 },
    { day: 9, phase: "EXPANSAO_FOLIAR", predicted: 4.087, observed: 4.124, min: 3.554, max: 5.271 },
    { day: 10, phase: "EXPANSAO_FOLIAR", predicted: 4.403, observed: 4.39, min: 3.62, max: 5.988 },
    { day: 11, phase: "EXPANSAO_FOLIAR", predicted: 4.751, observed: 4.78, min: 3.97, max: 6.846 },
    { day: 12, phase: "EXPANSAO_FOLIAR", predicted: 5.051, observed: 5.13, min: 4.014, max: 8.029 },
    { day: 13, phase: "EXPANSAO_FOLIAR", predicted: 5.055, observed: null, min: null, max: null },
    { day: 14, phase: "EXPANSAO_FOLIAR", predicted: 6.124, observed: 6.191, min: 4.223, max: 11.004 },
    { day: 15, phase: "ROSETA_E_ESTRESSE", predicted: 7.061, observed: 7.004, min: 4.297, max: 12.83 },
    { day: 16, phase: "ROSETA_E_ESTRESSE", predicted: 7.597, observed: 7.473, min: 4.23, max: 13.843 },
    { day: 17, phase: "ROSETA_E_ESTRESSE", predicted: 7.799, observed: 7.912, min: 4.266, max: 14.638 },
    { day: 18, phase: "ROSETA_E_ESTRESSE", predicted: 7.762, observed: 7.696, min: 3.434, max: 14.758 },
    { day: 19, phase: "ROSETA_E_ESTRESSE", predicted: 7.669, observed: 7.543, min: 3.535, max: 14.737 },
    { day: 20, phase: "ROSETA_E_ESTRESSE", predicted: 7.24, observed: 7.386, min: 3.221, max: 14.884 },
  ],
};

const state = {
  view: "overview",
  environment: "moon",
  regionIndex: 0,
  cropId: "arabidopsis",
  substrateId: "APOLLO_17",
  day: 11,
  missionSeconds: 11 * 86400 + 8 * 3600 + 42 * 60 + 16,
  playing: false,
  playTimer: null,
  playLastTimestamp: 0,
  lastSimulationRender: 0,
  simulationSpeed: 1,
  sound: false,
  solarMapOpen: false,
  rotationX: -8,
  rotationY: -12,
  zoom: 1,
  dragging: false,
  pointerX: 0,
  pointerY: 0,
  telemetryTick: 0,
  telemetry: {},
  telemetryHistory: [],
  telemetryMode: "simulation",
  habitat: core.createHabitatState({ environmentId: "moon", elapsedHours: 11 * 24 }),
  espTelemetry: null,
  espBridge: null,
  espConnected: false,
  espLastPacketAt: null,
  pendingHardwareRecommendation: null,
  biologyAccumulatedSuitability: 11 * 0.99,
  biologyElapsedDays: 11,
  biologicalFactor: 0.995,
  chartMetric: "temperature",
  planetRenderer: null,
  plantRenderer: null,
  logs: [],
  reports: [],
  lunaMode: "idle",
  lunaRecommendation: null,
  appliedRecommendationIds: [],
  controlEffects: {
    water: 0,
    temperature: 0,
    humidity: 0,
    light: 0,
    pressure: 0,
    health: 0,
    waterSavings: 0,
  },
  integratedDataset: [],
  integratedDatasetSource: null,
  integratedDatasetError: null,
  integratedSyncedRecordId: null,
};

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

const elements = {
  planetViewport: $("#planetViewport"),
  planetCanvas: $("#planetCanvas"),
  planetStage: $("#planetStage"),
  hotspotLayer: $("#hotspotLayer"),
  regionName: $("#regionName"),
  regionLight: $("#regionLight"),
  regionWater: $("#regionWater"),
  regionRisk: $("#regionRisk"),
  environmentTitle: $("#environmentTitle"),
  gravityValue: $("#gravityValue"),
  externalTempValue: $("#externalTempValue"),
  radiationValue: $("#radiationValue"),
  externalPressureValue: $("#externalPressureValue"),
  resourceValue: $("#resourceValue"),
  zoomValue: $("#zoomValue"),
  dayRange: $("#dayRange"),
  activeCropLabel: $("#activeCropLabel"),
  cropGrid: $("#cropGrid"),
  selectedCropName: $("#selectedCropName"),
  selectedCropScientific: $("#selectedCropScientific"),
  cropIllustration: $("#cropIllustration"),
  cropModelBadge: $("#cropModelBadge"),
  cropGermination: $("#cropGermination"),
  cropCycle: $("#cropCycle"),
  cropWater: $("#cropWater"),
  cropTemp: $("#cropTemp"),
  compatEnvironment: $("#compatEnvironment"),
  compatValue: $("#compatValue"),
  compatFill: $("#compatFill"),
  compatReason: $("#compatReason"),
  successValue: $("#successValue"),
  growthChart: $("#growthChart"),
  successChart: $("#successChart"),
  missionChart: $("#missionChart"),
  aiDrawer: $("#aiDrawer"),
  aiMessages: $("#aiMessages"),
  aiContext: $("#aiContext"),
  toastStack: $("#toastStack"),
  logStream: $("#logStream"),
  reportArchive: $("#reportArchive"),
};

const STORAGE_KEYS = {
  logs: "spacefarm.logs.v2",
  reports: "spacefarm.reports.v2",
};

function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

function finiteNumber(value, fallback = null) {
  if (value === null || value === undefined || value === "") return fallback;
  const number = Number(value);
  return Number.isFinite(number) ? number : fallback;
}

function titleCaseLabel(value) {
  return String(value || "N/D")
    .replaceAll("_", " ")
    .toLowerCase()
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

async function loadIntegratedDataset() {
  let lastError = null;
  for (const path of INTEGRATED_DATASET_PATHS) {
    try {
      const response = await fetch(path, { cache: "no-store" });
      if (!response.ok) throw new Error(`HTTP ${response.status}`);
      const records = await response.json();
      if (!Array.isArray(records) || !records.length) {
        throw new Error("JSON sem registros.");
      }
      state.integratedDataset = records;
      state.integratedDatasetSource = path;
      state.integratedDatasetError = null;
      return records;
    } catch (error) {
      lastError = error;
    }
  }
  state.integratedDataset = [];
  state.integratedDatasetSource = null;
  state.integratedDatasetError = lastError;
  return [];
}

function datasetRecord(group, day = state.day) {
  const rows = state.integratedDataset.filter((row) => row.condition_group === group);
  if (!rows.length) return null;
  const targetDay = Math.max(1, Math.round(Number(day) || 1));
  return rows.reduce((closest, row) => {
    if (!closest) return row;
    return Math.abs(Number(row.mission_day) - targetDay) <
      Math.abs(Number(closest.mission_day) - targetDay)
      ? row
      : closest;
  }, null);
}

function integratedContext(day = state.day) {
  const group = INTEGRATED_GROUPS[state.environment] || null;
  return {
    group,
    current: group ? datasetRecord(group, day) : null,
    earth: datasetRecord(INTEGRATED_GROUPS.earth, day),
    iss: datasetRecord(INTEGRATED_GROUPS.iss, day),
    lunar: datasetRecord(INTEGRATED_GROUPS.moon, day),
  };
}

function integratedTelemetryFields(day = state.day) {
  const context = integratedContext(day);
  const record = context.current;
  if (!record) return {};
  const transmission = finiteNumber(record.radiation_shielding_transmission_pct);
  const arabidopsisContext = state.cropId === "arabidopsis";
  const growthActual = arabidopsisContext
    ? finiteNumber(record.plant_height_mm)
    : null;
  const growthReference = arabidopsisContext
    ? finiteNumber(context.earth?.plant_height_mm ?? record.earth_control_height_mm)
    : null;
  return {
    integratedRecordId: record.record_id,
    integratedMissionDay: record.mission_day,
    integratedGroup: record.condition_group,
    evidenceClass: record.evidence_class,
    organism: record.organism,
    gravityG: finiteNumber(record.gravity_g),
    externalPressurePa: finiteNumber(record.external_pressure_pa),
    externalAtmosphere: record.external_atmosphere,
    externalTemperatureC: finiteNumber(record.lunar_surface_temp_c),
    externalTemperatureMinC: finiteNumber(record.lunar_surface_temp_min_c_source),
    externalTemperatureMaxC: finiteNumber(record.lunar_surface_temp_max_c_source),
    thermalCyclePhase: record.thermal_cycle_phase,
    dustIndex: finiteNumber(record.dust_activity_index_0_1),
    dustImpactPct: finiteNumber(record.dust_effect_on_habitat_efficiency_loss_pct),
    externalRadiationMsvDay: finiteNumber(record.external_radiation_dose_msv_day),
    internalDoseMsvDay: finiteNumber(record.greenhouse_internal_dose_msv_day),
    radiationMsvDay: finiteNumber(record.greenhouse_internal_dose_msv_day),
    radiationTransmissionPct: transmission,
    shieldingEfficiencyPct: transmission == null ? null : 100 - transmission,
    shieldingModel: record.shielding_model,
    pressure: finiteNumber(record.internal_pressure_kpa) == null
      ? null
      : finiteNumber(record.internal_pressure_kpa) * 10,
    oxygenPct: finiteNumber(record.internal_o2_pct),
    co2Ppm: finiteNumber(record.internal_co2_ppm),
    humidity: finiteNumber(record.internal_humidity_pct),
    temperature: finiteNumber(record.internal_temp_c),
    waterTransportIndex: finiteNumber(record.water_transport_efficiency_index),
    nutrientTransportIndex: finiteNumber(record.nutrient_transport_efficiency_index),
    reducedConvectionIndex: finiteNumber(record.reduced_convection_index_0_1),
    radiationMetabolismStressIndex: finiteNumber(
      record.radiation_metabolism_stress_index,
    ),
    growthActualMm: growthActual,
    growthPredictedMm: growthReference,
    growthVsPredictedPct: arabidopsisContext
      ? finiteNumber(record.growth_vs_earth_control_pct)
      : null,
    growthStageIntegrated: arabidopsisContext ? record.growth_stage : null,
    experimentalEvidence: record.experimental_evidence,
    analogueValidation: record.analogue_validation,
    dataLimitations: record.data_limitations,
    sourceLunarPhysics: record.source_lunar_physics,
    sourceLunarTemperature: record.source_lunar_temperature,
    sourceLunarAtmosphere: record.source_lunar_atmosphere,
    sourceRadiation: record.source_radiation,
    sourceHabitatAtmosphere: record.source_habitat_atmosphere,
    sourcePlantGrowth: record.source_plant_growth,
    sourceLunarDust: record.source_lunar_dust,
    closedAtmosphereStatus: "FECHADA / CONTROLADA",
    habitatControlStatus: "ECLSS / APH MODELADO",
  };
}

function syncHabitatFromIntegratedDataset(day = state.day, force = false) {
  if (state.telemetryMode !== "simulation") return;
  const fields = integratedTelemetryFields(day);
  if (!fields.integratedRecordId) return;
  if (!force && fields.integratedRecordId === state.integratedSyncedRecordId) return;
  state.habitat = core.deriveTelemetry({
    ...state.habitat,
    ...fields,
    source: "INTEGRATED_DATASET_MODEL",
    sourceQuality: "real_references_plus_explicit_modeling",
  });
  state.integratedSyncedRecordId = fields.integratedRecordId;
}

function currentEnvironment() {
  return environments[state.environment];
}

function currentCrop() {
  return crops.find((crop) => crop.id === state.cropId);
}

function isApollo17Mode(crop = currentCrop()) {
  return (
    crop.id === "arabidopsis" &&
    state.environment === "moon" &&
    state.substrateId === apollo17Protocol.substrate
  );
}

function interpolateValue(day, key) {
  const series = apollo17Protocol.development;
  const boundedDay = clamp(day, 0, apollo17Protocol.maxDay);
  const lowerIndex = Math.floor(boundedDay);
  const upperIndex = Math.ceil(boundedDay);
  const lower = series[lowerIndex];
  const upper = series[upperIndex];
  if (!lower || !upper) return null;
  const lowerValue = lower[key];
  const upperValue = upper[key];
  if (lowerIndex === upperIndex) return lowerValue;
  if (lowerValue == null || upperValue == null) {
    return key === "predicted" ? lowerValue ?? upperValue ?? null : null;
  }
  return lowerValue + (upperValue - lowerValue) * (boundedDay - lowerIndex);
}

function apollo17GrowthAt(day) {
  const earlyProgress = [0.015, 0.04, 0.09, 0.16, 0.267];
  const predicted = day < 4 ? null : interpolateValue(day, "predicted");
  const earlyIndex = Math.min(3, Math.max(0, Math.floor(day)));
  const earlyFraction = clamp(day - earlyIndex, 0, 1);
  const earlyRatio = earlyProgress[earlyIndex] +
    (earlyProgress[earlyIndex + 1] - earlyProgress[earlyIndex]) * earlyFraction;
  const visualRatio = predicted == null ? earlyRatio : predicted / apollo17Protocol.maxPredictedDiameter;
  return {
    predicted,
    observed: interpolateValue(day, "observed"),
    min: interpolateValue(day, "min"),
    max: interpolateValue(day, "max"),
    progress: clamp(visualRatio * 100, 1.5, 100),
  };
}

function formatNumber(value, digits = 1) {
  return Number(value).toFixed(digits).replace(".", ",");
}

function playTone(frequency = 520, duration = 0.06) {
  if (!state.sound || !window.AudioContext) return;
  const context = new AudioContext();
  const oscillator = context.createOscillator();
  const gain = context.createGain();
  oscillator.type = "sine";
  oscillator.frequency.value = frequency;
  gain.gain.setValueAtTime(0.025, context.currentTime);
  gain.gain.exponentialRampToValueAtTime(0.0001, context.currentTime + duration);
  oscillator.connect(gain).connect(context.destination);
  oscillator.start();
  oscillator.stop(context.currentTime + duration);
}

function showToast(title, message) {
  const toast = document.createElement("div");
  toast.className = "toast";
  toast.innerHTML = `<div><strong>${title}</strong><span>${message}</span></div>`;
  elements.toastStack.append(toast);
  window.setTimeout(() => {
    toast.style.opacity = "0";
    toast.style.transform = "translateX(30px)";
  }, 3400);
  window.setTimeout(() => toast.remove(), 3800);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function readStoredArray(key) {
  try {
    const value = JSON.parse(localStorage.getItem(key) || "[]");
    return Array.isArray(value) ? value : [];
  } catch (error) {
    console.warn(`SpaceFarm archive could not read ${key}.`, error);
    return [];
  }
}

function persistArchive() {
  try {
    localStorage.setItem(STORAGE_KEYS.logs, JSON.stringify(state.logs.slice(0, 500)));
    localStorage.setItem(STORAGE_KEYS.reports, JSON.stringify(state.reports.slice(0, 60)));
  } catch (error) {
    console.warn("SpaceFarm archive storage is unavailable.", error);
  }
  updateArchiveMetrics();
}

function archiveSize() {
  const content = JSON.stringify({ logs: state.logs, reports: state.reports });
  return new Blob([content]).size;
}

function formatLocalDate(isoDate, compact = false) {
  const date = new Date(isoDate);
  return new Intl.DateTimeFormat("pt-BR", compact
    ? { hour: "2-digit", minute: "2-digit" }
    : { dateStyle: "short", timeStyle: "medium" }).format(date);
}

function updateArchiveMetrics() {
  if (!$("#logCount")) return;
  $("#logCount").textContent = state.logs.length;
  $("#reportCount").textContent = state.reports.length;
  $("#lastReportTime").textContent = state.reports[0]
    ? formatLocalDate(state.reports[0].createdAt, true)
    : "--:--";
  const bytes = archiveSize();
  $("#storageUsage").textContent = bytes < 1024
    ? `${bytes} B`
    : `${formatNumber(bytes / 1024)} KB`;
}

function addLog(level, source, message, details = {}) {
  state.logs.unshift({
    id: `LOG-${Date.now()}-${Math.random().toString(16).slice(2, 7)}`,
    createdAt: new Date().toISOString(),
    level,
    source,
    message,
    environment: state.environment,
    crop: state.cropId,
    day: state.day,
    details,
  });
  state.logs = state.logs.slice(0, 500);
  persistArchive();
  renderLogs();
}

function renderLogs() {
  if (!elements.logStream) return;
  const level = $("#logLevelFilter")?.value || "all";
  const search = ($("#logSearch")?.value || "").trim().toLowerCase();
  const logs = state.logs.filter((entry) => {
    const matchesLevel = level === "all" || entry.level === level;
    const haystack = `${entry.source} ${entry.message} ${entry.environment} ${entry.crop}`.toLowerCase();
    return matchesLevel && (!search || haystack.includes(search));
  });

  if (!logs.length) {
    elements.logStream.innerHTML =
      '<div class="empty-data">Nenhum evento corresponde aos filtros atuais.</div>';
    return;
  }

  elements.logStream.innerHTML = logs.map((entry) => `
    <div class="log-row ${escapeHtml(entry.level)}" title="${escapeHtml(entry.message)}">
      <i></i>
      <time datetime="${escapeHtml(entry.createdAt)}">${escapeHtml(formatLocalDate(entry.createdAt, true))}</time>
      <b>${escapeHtml(entry.source)}</b>
      <span>${escapeHtml(entry.message)}</span>
    </div>
  `).join("");
}

function reportText(report) {
  const provenance = report.provenance || {};
  const biology = report.biology || {};
  const validation = report.lunaValidation || { passed: 0, total: 0 };
  return [
    "SPACEFARM BOX - MISSION REPORT",
    `ID: ${report.id}`,
    `Gerado em: ${formatLocalDate(report.createdAt)}`,
    `Ambiente: ${report.environment}`,
    `Regiao: ${report.region}`,
    `Cultivo: ${report.crop}`,
    `Dia do ciclo: ${report.day}/${report.cycle}`,
    `Estagio: ${report.stage}`,
    "",
    "TELEMETRIA",
    `Origem: ${provenance.telemetrySource || report.telemetry.source || "LEGADO"}`,
    `Schema: ${provenance.schemaVersion || "spacefarm.telemetry.v1"}`,
    `Temperatura: ${nullableFormat(report.telemetry.temperature, 1, " C")}`,
    `Umidade do ar: ${nullableFormat(report.telemetry.humidity, 1, "%")}`,
    `Umidade do substrato: ${nullableFormat(
      report.telemetry.soilMoisture ?? report.telemetry.water,
      1,
      "%",
    )}`,
    `Pressao interna: ${nullableFormat(report.telemetry.pressure, 1, " hPa")}`,
    `PPFD: ${nullableFormat(report.telemetry.ppfd, 0, " umol/m2/s")}`,
    `CO2: ${nullableFormat(report.telemetry.co2Ppm, 0, " ppm")}`,
    `O2: ${nullableFormat(report.telemetry.oxygenPct, 2, "%")}`,
    `Radiacao externa: ${nullableFormat(report.telemetry.externalRadiationMsvDay, 3, " mSv/d")}`,
    `Radiacao interna: ${nullableFormat(report.telemetry.radiationMsvDay, 3, " mSv/d")}`,
    `Transmissao da blindagem: ${nullableFormat(report.telemetry.radiationTransmissionPct, 1, "%")}`,
    `Poeira lunar: ${nullableFormat(report.telemetry.dustIndex, 3)}`,
    `Impacto da poeira: ${nullableFormat(report.telemetry.dustImpactPct, 2, "%")}`,
    `Transporte de agua: ${nullableFormat(report.telemetry.waterTransportIndex, 3)}`,
    `Transporte de nutrientes: ${nullableFormat(report.telemetry.nutrientTransportIndex, 3)}`,
    `Crescimento integrado / referencia: ${nullableFormat(report.telemetry.growthActualMm, 2, " mm")} / ${nullableFormat(report.telemetry.growthPredictedMm, 2, " mm")}`,
    `Crescimento vs controle terrestre: ${nullableFormat(report.telemetry.growthVsPredictedPct, 2, "%")}`,
    `pH: ${nullableFormat(report.telemetry.ph, 2)}`,
    `EC: ${nullableFormat(report.telemetry.ec, 2, " mS/cm")}`,
    `Saude do cenario: ${nullableFormat(report.telemetry.health, 1, "%")}`,
    `Crescimento do cenario: ${nullableFormat(report.telemetry.growth, 1, "%")}`,
    `Fator biologico acumulado: ${nullableFormat(biology.environmentalFactor, 3)}`,
    "",
    `Analise Luna AI: ${report.analysis}`,
    `Confianca operacional: ${report.confidence}%`,
    `Validacao do motor de decisao: ${validation.passed}/${validation.total}`,
    `Classe do modelo: ${biology.modelClass || "RELATORIO LEGADO"}`,
    `Limitacao: ${biology.note || "Sem metadados de incerteza nesta versao."}`,
    `Grupo integrado: ${provenance.integratedGroup || "N/D"}`,
    `Registro integrado: ${provenance.integratedRecordId || "N/D"}`,
    `Dataset: ${provenance.integratedDatasetSource || "N/D"}`,
    "",
    "Armazenamento: SpaceFarm Local Archive / navegador local",
  ].join("\n");
}

function downloadBlob(filename, content, type) {
  const url = URL.createObjectURL(new Blob([content], { type }));
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  document.body.append(anchor);
  anchor.click();
  anchor.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function downloadReport(reportId) {
  const report = state.reports.find((item) => item.id === reportId);
  if (!report) return;
  downloadBlob(`${report.id}.txt`, reportText(report), "text/plain;charset=utf-8");
  addLog("success", "DATA VAULT", `Relatorio ${report.id} exportado para Downloads.`);
  showToast("Download iniciado", `${report.id}.txt enviado para a pasta Downloads.`);
}

function renderReports() {
  if (!elements.reportArchive) return;
  if (!state.reports.length) {
    elements.reportArchive.innerHTML =
      '<div class="empty-data">Nenhum relatorio foi gerado ainda.<br>Use GERAR RELATORIO para consolidar a missao.</div>';
    updateArchiveMetrics();
    return;
  }

  elements.reportArchive.innerHTML = state.reports.map((report) => `
    <div class="report-entry">
      <span class="report-entry-icon">SF<br>RPT</span>
      <span>
        <strong>${escapeHtml(report.id)}</strong>
        <small>${escapeHtml(report.environment)} / ${escapeHtml(report.crop)} / ${escapeHtml(formatLocalDate(report.createdAt))}</small>
      </span>
      <button type="button" data-download-report="${escapeHtml(report.id)}">BAIXAR TXT</button>
    </div>
  `).join("");

  $$("[data-download-report]", elements.reportArchive).forEach((button) => {
    button.addEventListener("click", () => downloadReport(button.dataset.downloadReport));
  });
  updateArchiveMetrics();
}

function loadArchive() {
  state.logs = readStoredArray(STORAGE_KEYS.logs);
  state.reports = readStoredArray(STORAGE_KEYS.reports);
  if (!state.logs.length) {
    const now = Date.now();
    state.logs = [
      {
        id: "LOG-BOOT",
        createdAt: new Date(now).toISOString(),
        level: "success",
        source: "CORE",
        message: "Simulador SpaceFarm Box inicializado.",
        environment: "moon",
        crop: "lettuce",
        day: 11,
        details: {},
      },
      {
        id: "LOG-SENSOR",
        createdAt: new Date(now - 180000).toISOString(),
        level: "info",
        source: "ESP SF-01",
        message: "Pacote de telemetria ambiental sincronizado.",
        environment: "moon",
        crop: "lettuce",
        day: 11,
        details: {},
      },
      {
        id: "LOG-AI",
        createdAt: new Date(now - 420000).toISOString(),
        level: "warning",
        source: "LUNA AI",
        message: "Reserva hidrica projetada para observacao no proximo fotoperiodo.",
        environment: "moon",
        crop: "lettuce",
        day: 11,
        details: {},
      },
    ];
    persistArchive();
  }
  renderLogs();
  renderReports();
}

function switchView(view) {
  state.view = view;
  $$(".nav-item[data-view], .top-nav-item[data-view]").forEach((button) => {
    button.classList.toggle("active", button.dataset.view === view);
  });
  $$(".view").forEach((section) => {
    section.classList.toggle("active", section.id === `view-${view}`);
  });
  window.scrollTo({ top: 0, behavior: "smooth" });
  if (view === "control") {
    window.setTimeout(() => drawMissionChart(), 80);
  }
  if (view === "cultivation") {
    window.setTimeout(() => drawSuccessChart(), 80);
  }
  if (view === "reports") {
    renderLogs();
    renderReports();
  }
  if (view === "environments") {
    updateIntegratedDatasetDisplays(state.telemetry);
  }
  playTone(420);
}

function renderEnvironment() {
  const environment = currentEnvironment();
  elements.environmentTitle.innerHTML =
    `${environment.name.toUpperCase()} <small>${environment.sector.toUpperCase()}</small>`;
  elements.gravityValue.textContent = environment.gravity;
  elements.externalTempValue.textContent = environment.temperature;
  elements.radiationValue.textContent = environment.radiation;
  elements.externalPressureValue.textContent = environment.pressure;
  elements.resourceValue.textContent = environment.resources;
  elements.compatEnvironment.textContent = environment.name.toUpperCase();

  elements.planetViewport.className = `planet-webgl ${environment.className}`;
  elements.planetViewport.setAttribute(
    "aria-label",
    `${environment.name} 3D interativo. Arraste para girar e use a roda para ampliar.`,
  );
  state.planetRenderer?.setEnvironment(state.environment);
  updatePlanetTransform();

  $$(".environment-chip").forEach((button) => {
    button.classList.toggle("active", button.dataset.environment === state.environment);
  });

  state.regionIndex = 0;
  renderHotspots();
  renderCropDetails();
  updateTelemetry(true);
  updateAiContext();
}

function selectEnvironment(environmentId) {
  const previousEnvironment = currentEnvironment().name;
  resetLunaControlState();
  state.environment = environmentId;
  if (state.telemetryMode === "simulation") resetHabitatSimulation(state.day);
  state.solarMapOpen = false;
  elements.planetStage.classList.remove("solar-mode");
  $("#toggleSolarMap").textContent = "MAPA ORBITAL";
  renderEnvironment();
  renderCropCards($(".filter-chip.active")?.dataset.filter || "all");
  addLog(
    "info",
    "NAVIGATION",
    `Ambiente alterado de ${previousEnvironment} para ${currentEnvironment().name}.`,
  );
  showToast("Destino atualizado", `${currentEnvironment().name} carregado no simulador.`);
  playTone(510);
}

function renderHotspots() {
  const environment = currentEnvironment();
  elements.hotspotLayer.innerHTML = "";

  environment.regions.forEach((region, index) => {
    const button = document.createElement("button");
    button.type = "button";
    button.className = `hotspot${index === state.regionIndex ? " active" : ""}`;
    button.style.left = `${region.x}%`;
    button.style.top = `${region.y}%`;
    button.setAttribute("aria-label", `Selecionar ${region.name}`);
    button.innerHTML = `<span class="hotspot-label">${region.name.toUpperCase()}</span>`;
    button.addEventListener("click", (event) => {
      event.stopPropagation();
      state.regionIndex = index;
      renderHotspots();
      addLog("info", "SURFACE MAP", `Regiao ${region.name} selecionada para analise.`);
      playTone(620);
    });
    elements.hotspotLayer.append(button);
  });

  const region = environment.regions[state.regionIndex];
  elements.regionName.textContent = region.name;
  elements.regionLight.textContent = region.light;
  elements.regionWater.textContent = region.water;
  elements.regionRisk.textContent = region.risk;
  elements.regionRisk.style.color =
    region.risk === "Baixo" ? "var(--green)" :
      region.risk === "Médio" ? "var(--amber)" : "var(--red)";
}

function updatePlanetTransform() {
  state.planetRenderer?.setView(state.rotationX, state.rotationY, state.zoom);
  elements.zoomValue.textContent = `${Math.round(state.zoom * 100)}%`;
}

function setZoom(value) {
  state.zoom = clamp(value, 0.76, 1.42);
  updatePlanetTransform();
}

function setupPlanetInteraction() {
  const sphere = elements.planetViewport;

  sphere.addEventListener("pointerdown", (event) => {
    if (event.target.closest(".hotspot")) return;
    event.preventDefault();
    sphere.focus({ preventScroll: true });
    state.dragging = true;
    state.pointerX = event.clientX;
    state.pointerY = event.clientY;
    elements.planetViewport.classList.add("dragging");
    state.planetRenderer?.setInteracting(true);
    sphere.setPointerCapture(event.pointerId);
  });

  sphere.addEventListener("pointermove", (event) => {
    if (!state.dragging) return;
    event.preventDefault();
    const deltaX = event.clientX - state.pointerX;
    const deltaY = event.clientY - state.pointerY;
    state.rotationY += deltaX * 0.34;
    state.rotationX = clamp(state.rotationX - deltaY * 0.24, -35, 35);
    state.pointerX = event.clientX;
    state.pointerY = event.clientY;
    updatePlanetTransform();
  });

  const stopDragging = (event) => {
    state.dragging = false;
    elements.planetViewport.classList.remove("dragging");
    state.planetRenderer?.setInteracting(false);
    if (event.pointerId !== undefined && sphere.hasPointerCapture(event.pointerId)) {
      sphere.releasePointerCapture(event.pointerId);
    }
  };

  sphere.addEventListener("pointerup", stopDragging);
  sphere.addEventListener("pointercancel", stopDragging);
  sphere.addEventListener("wheel", (event) => {
    event.preventDefault();
    setZoom(state.zoom + (event.deltaY < 0 ? 0.08 : -0.08));
  }, { passive: false });

  sphere.addEventListener("keydown", (event) => {
    const rotationKeys = ["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"];
    const zoomKeys = ["+", "=", "-"];
    if (!rotationKeys.includes(event.key) && !zoomKeys.includes(event.key)) return;
    event.preventDefault();
    state.planetRenderer?.setInteracting(true);
    if (event.key === "ArrowLeft") state.rotationY -= 8;
    if (event.key === "ArrowRight") state.rotationY += 8;
    if (event.key === "ArrowUp") state.rotationX = clamp(state.rotationX + 6, -35, 35);
    if (event.key === "ArrowDown") state.rotationX = clamp(state.rotationX - 6, -35, 35);
    if (event.key === "+" || event.key === "=") setZoom(state.zoom + 0.08);
    if (event.key === "-") setZoom(state.zoom - 0.08);
    updatePlanetTransform();
  });

  sphere.setAttribute("tabindex", "0");
  sphere.setAttribute("role", "application");
  sphere.setAttribute(
    "aria-label",
    "Corpo celeste 3D interativo. Arraste para girar, use a roda para zoom e as setas no teclado para rotacionar.",
  );
}

function currentAgronomicContext() {
  return {
    environmentId: state.environment,
    cropId: state.cropId,
    substrateId: state.substrateId,
    day: state.day,
  };
}

function activeTelemetrySource() {
  return state.telemetryMode === "hardware" && state.espTelemetry
    ? state.espTelemetry
    : state.habitat;
}

function nullableFormat(value, digits, suffix = "") {
  return value == null || !Number.isFinite(Number(value))
    ? "N/D"
    : `${formatNumber(Number(value), digits)}${suffix}`;
}

function telemetryProvenance(metric) {
  const source = activeTelemetrySource();
  if (source.source === "INTEGRATED_DATASET_MODEL") return "DATASET + MODELO";
  if (source.source !== "ESP32") return "MODELO";
  if (metric === "ppfd") return source.lux == null ? "INDISPONIVEL" : "DERIVADO LDR";
  return source.sensorAvailability?.[metric] ? "SENSOR" : "INDISPONIVEL";
}

function calculateTelemetry() {
  const activeSource = activeTelemetrySource();
  const integrated = integratedTelemetryFields();
  const source = { ...activeSource, ...integrated };
  if (activeSource.source === "ESP32") {
    [
      "temperature",
      "humidity",
      "soilMoisture",
      "reservoir",
      "pressure",
      "ppfd",
      "co2Ppm",
      "oxygenPct",
      "radiationMsvDay",
    ].forEach((metric) => {
      if (activeSource[metric] != null) source[metric] = activeSource[metric];
    });
  }
  const suitability = core.agronomicSuitability(source, currentAgronomicContext());
  const assessment = core.assessTelemetry(source, currentAgronomicContext());
  const baselineGrowth = growthProgress(state.day, currentCrop().cycle, 1.55, currentCrop());
  const integratedGrowthFactor = source.growthVsPredictedPct == null
    ? 1
    : clamp(source.growthVsPredictedPct / 100, 0.35, 1.15);
  const growth = clamp(
    baselineGrowth * state.biologicalFactor * integratedGrowthFactor,
    0,
    100,
  );
  const healthPenalty = assessment.critical * 18 + assessment.attention * 6;
  const health = clamp(suitability.suitability * 100 - healthPenalty, 5, 100);
  return {
    ...source,
    light: source.ppfd,
    water: source.reservoir,
    co2: source.co2Ppm,
    oxygen: source.oxygenPct,
    growth,
    baselineGrowth,
    health,
    suitability,
    assessment,
  };
}

function updateActuatorDisplay(telemetry) {
  const actuators = telemetry.actuators || {};
  $("#actuatorAutoState").textContent = actuators.automatic ? "ON" : "OFF";
  $("#actuatorPumpState").textContent = actuators.pump ? "ON" : "OFF";
  $("#actuatorFanState").textContent = actuators.fan ? "ON" : "OFF";
  $("#actuatorLightState").textContent = actuators.light ? "ON" : "OFF";
}

function updateTelemetrySourceDisplay(telemetry) {
  const hardware = telemetry.source === "ESP32";
  const integrated = Boolean(telemetry.integratedRecordId);
  $("#telemetryLiveBadge").innerHTML =
    `<i></i> ${hardware ? "ESP32 + DATASET" : integrated ? "DATASET + MODELO" : "MODELO"}`;
  $("#telemetrySourceBadge").textContent = hardware
    ? `ESP32 / ${telemetry.schemaVersion || core.SCHEMA_VERSION}`
    : integrated
      ? `DATASET INTEGRADO / CORE ${core.VERSION}`
      : `MODELO FISICO / CORE ${core.VERSION}`;
  $("#espLastUpdate").textContent = hardware && state.espLastPacketAt
    ? formatLocalDate(state.espLastPacketAt, true)
    : "SIMULACAO LOCAL";
  $("#connectEsp32").textContent = state.espConnected ? "ESP32 CONECTADO" : "CONECTAR ESP32";
  $("#connectEsp32").disabled = state.espConnected;
}

function radiationRiskLabel(telemetry) {
  const statuses = telemetry.assessment?.statuses || {};
  if (
    statuses.internalDoseMsvDay?.level === "CRITICAL" ||
    statuses.externalRadiationMsvDay?.level === "CRITICAL"
  ) return "CRITICO";
  if (
    statuses.internalDoseMsvDay?.level === "ATTENTION" ||
    statuses.externalRadiationMsvDay?.level === "ATTENTION" ||
    statuses.radiationTransmissionPct?.level === "ATTENTION"
  ) return "ATENCAO";
  return "NORMAL";
}

function setText(selector, value) {
  const element = $(selector);
  if (element) element.textContent = value;
}

function updateIntegratedDatasetDisplays(telemetry) {
  if (!telemetry) return;
  const loaded = state.integratedDataset.length > 0;
  const sourceName = state.integratedDatasetSource?.split("/").at(-1) || "indisponível";
  const radiationRisk = radiationRiskLabel(telemetry);
  const externalPressureHpa = telemetry.externalPressurePa == null
    ? null
    : telemetry.externalPressurePa / 100;
  const temperatureRange = telemetry.externalTemperatureMinC == null
    ? nullableFormat(telemetry.externalTemperatureC, 1, " °C")
    : `${nullableFormat(telemetry.externalTemperatureC, 1, " °C")} ` +
      `(${nullableFormat(telemetry.externalTemperatureMinC, 0)} / ` +
      `${nullableFormat(telemetry.externalTemperatureMaxC, 0)} °C)`;
  const sourceSummary = telemetry.sourcePlantGrowth
    ? "NASA OSDR/GeneLab + referências lunares, RadLab, ECLSS e APH"
    : "Cenário conceitual sem grupo integrado específico";

  setText(
    "#datasetLoadStatus",
    loaded
      ? `${state.integratedDataset.length} REGISTROS / ${sourceName}`
      : `FALHA NO DATASET / ${state.integratedDatasetError?.message || "SEM DADOS"}`,
  );
  setText("#environmentDatasetStatus", loaded ? "DATASET LOCAL CARREGADO" : "FALLBACK DO CORE");
  setText(
    "#environmentRecordLabel",
    telemetry.integratedRecordId
      ? `REGISTRO ${telemetry.integratedRecordId} / DIA ${telemetry.integratedMissionDay}`
      : "SEM REGISTRO PARA ESTE AMBIENTE",
  );
  setText(
    "#environmentEvidenceClass",
    titleCaseLabel(telemetry.evidenceClass || "cenário conceitual"),
  );
  setText(
    "#environmentLimitations",
    telemetry.dataLimitations ||
      "Este ambiente usa parâmetros conceituais e não possui grupo específico no dataset integrado.",
  );

  setText("#thermalCycleValue", titleCaseLabel(telemetry.thermalCyclePhase));
  setText("#dustIndexValue", nullableFormat(telemetry.dustIndex, 2));
  if (telemetry.gravityG != null) {
    setText("#gravityValue", nullableFormat(telemetry.gravityG, 3, " g"));
  }
  if (telemetry.externalTemperatureC != null) {
    setText("#externalTempValue", temperatureRange);
  }
  if (telemetry.externalRadiationMsvDay != null) {
    setText(
      "#radiationValue",
      nullableFormat(telemetry.externalRadiationMsvDay, 3, " mSv/d"),
    );
  }
  if (externalPressureHpa != null) {
    setText("#externalPressureValue", nullableFormat(externalPressureHpa, 9, " hPa"));
  }
  setText("#externalRadiationValue", nullableFormat(telemetry.externalRadiationMsvDay, 3, " mSv/d"));
  setText("#internalDoseValue", nullableFormat(telemetry.internalDoseMsvDay, 3, " mSv/d"));
  setText("#shieldingEfficiencyValue", nullableFormat(telemetry.shieldingEfficiencyPct, 0, "%"));
  setText("#radiationTransmissionValue", nullableFormat(telemetry.radiationTransmissionPct, 0, "%"));
  setText("#radiationRiskValue", radiationRisk);
  setText("#closedAtmosphereValue", telemetry.closedAtmosphereStatus || "CONTROLADA / MODELADA");
  setText(
    "#waterTransportValue",
    `${nullableFormat(telemetry.waterTransportIndex, 2)} / ` +
      `${nullableFormat(telemetry.nutrientTransportIndex, 2)}`,
  );
  setText("#reducedConvectionValue", nullableFormat(telemetry.reducedConvectionIndex, 2));
  setText(
    "#metabolismStressValue",
    nullableFormat(telemetry.radiationMetabolismStressIndex, 3),
  );
  setText(
    "#dustImpactValue",
    `${nullableFormat(telemetry.dustIndex, 2)} / ${nullableFormat(telemetry.dustImpactPct, 1, "%")}`,
  );
  setText(
    "#growthComparisonValue",
    `${nullableFormat(telemetry.growthActualMm, 2)} / ` +
      `${nullableFormat(telemetry.growthPredictedMm, 2, " mm")}`,
  );
  setText("#earthControlValue", nullableFormat(telemetry.growthVsPredictedPct, 1, "%"));
  setText("#evidenceGroupValue", telemetry.integratedGroup || "SEM GRUPO INTEGRADO");
  setText("#evidenceValidationValue", telemetry.analogueValidation || "Cenário conceitual");
  setText("#evidenceOrganismValue", telemetry.organism || currentCrop().scientific);
  setText("#evidenceSourceValue", sourceSummary);

  setText("#hudGravity", nullableFormat(telemetry.gravityG, 3, " g"));
  setText("#hudRadiation", nullableFormat(telemetry.externalRadiationMsvDay, 2));
  setText("#hudInternalDose", nullableFormat(telemetry.internalDoseMsvDay, 2));
  setText("#hudPressure", nullableFormat(telemetry.pressure == null ? null : telemetry.pressure / 10, 1, " kPa"));
  setText("#hudOxygen", nullableFormat(telemetry.oxygenPct, 2, "%"));
  setText("#hudCo2", nullableFormat(telemetry.co2Ppm, 0, " ppm"));
  setText("#hudDust", nullableFormat(telemetry.dustIndex, 2));
  setText(
    "#hudGrowth",
    `${nullableFormat(telemetry.growthActualMm, 1)} / ${nullableFormat(telemetry.growthPredictedMm, 1)}`,
  );

  setText("#envGravityValue", nullableFormat(telemetry.gravityG, 3, " g"));
  setText("#envExternalPressureValue", nullableFormat(externalPressureHpa, 9, " hPa"));
  setText("#envExternalTempValue", temperatureRange);
  setText("#envThermalCycleValue", titleCaseLabel(telemetry.thermalCyclePhase));
  setText("#envDustValue", nullableFormat(telemetry.dustIndex, 3));
  setText("#envDustImpactValue", nullableFormat(telemetry.dustImpactPct, 2, "%"));
  setText("#envExternalRadiationValue", nullableFormat(telemetry.externalRadiationMsvDay, 4, " mSv/d"));
  setText("#envInternalDoseValue", nullableFormat(telemetry.internalDoseMsvDay, 4, " mSv/d"));
  setText("#envShieldingValue", nullableFormat(telemetry.shieldingEfficiencyPct, 0, "%"));
  setText("#envTransmissionValue", nullableFormat(telemetry.radiationTransmissionPct, 0, "%"));
  setText("#envRadiationRiskValue", radiationRisk);
  setText("#envShieldingModelValue", titleCaseLabel(telemetry.shieldingModel));
  setText("#envOxygenValue", nullableFormat(telemetry.oxygenPct, 2, "%"));
  setText("#envCo2Value", nullableFormat(telemetry.co2Ppm, 0, " ppm"));
  setText("#envInternalPressureValue", nullableFormat(telemetry.pressure == null ? null : telemetry.pressure / 10, 1, " kPa"));
  setText("#envHumidityValue", nullableFormat(telemetry.humidity, 1, "%"));
  setText("#envAtmosphereStatusValue", telemetry.closedAtmosphereStatus || "MODELADA");
  setText("#envHabitatControlValue", telemetry.habitatControlStatus || "CORE FÍSICO");
  setText(
    "#envTransportValue",
    `${nullableFormat(telemetry.waterTransportIndex, 3)} / ` +
      `${nullableFormat(telemetry.nutrientTransportIndex, 3)}`,
  );
  setText("#envConvectionValue", nullableFormat(telemetry.reducedConvectionIndex, 2));
  setText("#envMetabolismValue", nullableFormat(telemetry.radiationMetabolismStressIndex, 3));
  setText("#envGrowthValue", nullableFormat(telemetry.growthVsPredictedPct, 2, "%"));
  setText("#envGrowthStageValue", titleCaseLabel(telemetry.growthStageIntegrated));
  setText("#envOrganismValue", telemetry.organism || currentCrop().scientific);
  setText("#envConditionGroupValue", telemetry.integratedGroup || "SEM GRUPO");
  setText("#envValidationValue", telemetry.analogueValidation || "Cenário conceitual");
  setText("#envSourceValue", sourceSummary);

  const plantScene = $("#plantHologram");
  const highRadiation = radiationRisk !== "NORMAL";
  const highDust = finiteNumber(telemetry.dustIndex, 0) > 0.45;
  const critical = telemetry.assessment?.risk === "CRITICO";
  plantScene?.classList.toggle("radiation-high", highRadiation);
  plantScene?.classList.toggle("dust-high", highDust);
  plantScene?.classList.toggle("critical-risk", critical);
  $("#activeAlert")?.classList.toggle("critical-risk", critical);
  elements.aiDrawer?.classList.toggle("critical-risk", critical);
}

function updateTelemetry(force = false) {
  if (!force) state.telemetryTick += 1;
  state.telemetry = calculateTelemetry();
  const telemetry = state.telemetry;
  const now = Date.now();
  const lastHistory = state.telemetryHistory.at(-1);
  if (!lastHistory || now - lastHistory.recordedAt >= 500) {
    state.telemetryHistory.push({
      recordedAt: now,
      temperature: telemetry.temperature,
      humidity: telemetry.humidity,
      oxygen: telemetry.oxygenPct,
    });
    state.telemetryHistory = state.telemetryHistory.slice(-180);
  }

  $("#tempValue").textContent = nullableFormat(telemetry.temperature, 1, " °C");
  $("#humidityValue").textContent = nullableFormat(telemetry.humidity, 1, "%");
  $("#lightValue").textContent = nullableFormat(telemetry.ppfd, 0, " umol/m2/s");
  $("#pressureValue").textContent = nullableFormat(telemetry.pressure, 0, " hPa");
  $("#waterValue").textContent = nullableFormat(telemetry.reservoir, 1, "%");
  $("#co2Value").textContent = nullableFormat(telemetry.co2Ppm, 0, " ppm");
  $("#oxygenValue").textContent = nullableFormat(telemetry.oxygenPct, 2, "% O2");
  $("#soilMoistureValue").textContent = nullableFormat(telemetry.soilMoisture, 1, "%");
  $("#vpdValue").textContent = nullableFormat(telemetry.vpd, 2, " kPa");
  $("#internalRadiationValue").textContent =
    nullableFormat(telemetry.radiationMsvDay, 3, " mSv/d");
  $("#phValue").textContent = nullableFormat(telemetry.ph, 2);
  $("#ecValue").textContent = nullableFormat(telemetry.ec, 2, " mS/cm");
  $("#dliValue").textContent = nullableFormat(telemetry.dli, 2, " mol/m2/d");
  $("#lightProvenance").textContent = telemetryProvenance("ppfd");
  $("#co2Provenance").textContent = telemetryProvenance("co2Ppm");
  $("#soilProvenance").textContent = telemetryProvenance("soilMoisture");
  $("#radiationProvenance").textContent = telemetryProvenance("radiationMsvDay");
  $("#phProvenance").textContent = telemetryProvenance("ph");
  $("#ecProvenance").textContent = telemetryProvenance("ec");
  $("#healthValue").textContent = Math.round(telemetry.health);
  $("#growthGaugeValue").textContent = Math.round(telemetry.growth);
  $("#gasTrackFill").style.width = `${clamp((telemetry.oxygenPct ?? 0) / 23.5 * 100, 8, 98)}%`;

  $$(".radial-gauge")[0].style.setProperty("--value", telemetry.health);
  $$(".radial-gauge")[1].style.setProperty("--value", telemetry.growth);
  updateTelemetrySourceDisplay(telemetry);
  updateActuatorDisplay(telemetry);
  $("#controlAvailabilityValue").textContent =
    `${telemetry.assessment.availableMetrics} / ${telemetry.assessment.totalMetrics}`;
  $("#controlSourceLabel").textContent =
    telemetry.source === "ESP32"
      ? "Pacote ESP32 + dataset"
      : telemetry.integratedRecordId
        ? "Dataset integrado + core"
        : "Modelo fisico";
  $("#controlWaterRecoveryValue").textContent =
    nullableFormat(telemetry.waterRecoveredPct, 1, "%");
  const actionCount = telemetry.assessment.recommendations.filter(
    (item) => item.status !== "monitoring",
  ).length;
  $("#controlAlertValue").textContent = String(actionCount).padStart(2, "0");
  $("#controlRiskLabel").textContent = `Risco ${telemetry.assessment.risk.toLowerCase()}`;
  $("#moduleCropValue").textContent = currentCrop().shortName;
  $("#moduleStageValue").textContent =
    $(`#stageName${stageForDay(state.day, currentCrop().cycle)}`)?.textContent || "N/D";
  $("#moduleHealthValue").textContent = `${Math.round(telemetry.health)}%`;
  $("#moduleHealthBar").style.width = `${telemetry.health}%`;
  $("#moduleHarvestValue").textContent =
    `${formatNumber(Math.max(0, currentCrop().cycle - state.day), 1)} dias`;
  $("#moduleSourceStatus").textContent = telemetry.source === "ESP32" ? "ESP32" : "MODELO";
  updateIntegratedDatasetDisplays(telemetry);

  const priority = telemetry.assessment.recommendations[0];
  $("#alertTitle").textContent = priority?.title || "Habitat dentro dos guardrails";
  $("#alertText").textContent = priority?.description ||
    `Risco ${telemetry.assessment.risk}; ${telemetry.assessment.availableMetrics}/${telemetry.assessment.totalMetrics} variaveis avaliadas.`;
  if (!state.lunaRecommendation) refreshLunaRecommendation(true);
  else updateAiDiagnostics();
}

function accumulateBiology(deltaDays) {
  if (deltaDays <= 0) return;
  const suitability = core.agronomicSuitability(
    activeTelemetrySource(),
    currentAgronomicContext(),
  );
  state.biologyAccumulatedSuitability += suitability.suitability * deltaDays;
  state.biologyElapsedDays += deltaDays;
  const average = state.biologyElapsedDays > 0
    ? state.biologyAccumulatedSuitability / state.biologyElapsedDays
    : suitability.suitability;
  state.biologicalFactor = clamp(0.55 + average * 0.45, 0.35, 1);
}

function advanceModels(deltaDays) {
  const boundedDays = clamp(Number(deltaDays) || 0, 0, 2);
  if (boundedDays <= 0) return;
  if (state.telemetryMode === "simulation") {
    let remainingHours = boundedDays * 24;
    while (remainingHours > 0) {
      const dtHours = Math.min(remainingHours, 6);
      state.habitat = core.stepHabitat(state.habitat, {
        environmentId: state.environment,
        dtHours,
        photoperiodHours: 16,
      });
      remainingHours -= dtHours;
    }
  }
  accumulateBiology(boundedDays);
  state.telemetry = calculateTelemetry();
}

function resetHabitatSimulation(targetDay = state.day) {
  state.integratedSyncedRecordId = null;
  state.habitat = core.createHabitatState({
    environmentId: state.environment,
    elapsedHours: 0,
  });
  state.biologyAccumulatedSuitability = 0;
  state.biologyElapsedDays = 0;
  state.biologicalFactor = 1;
  let remainingDays = Math.max(0, Number(targetDay) || 0);
  while (remainingDays > 0) {
    const stepDays = Math.min(remainingDays, 0.25);
    advanceModels(stepDays);
    remainingDays -= stepDays;
  }
  syncHabitatFromIntegratedDataset(targetDay, true);
}

function renderCropCards(filter = "all") {
  const visibleCrops = crops.filter((crop) => {
    if (filter === "all") return true;
    return crop.category === filter;
  });

  elements.cropGrid.innerHTML = "";
  visibleCrops.forEach((crop) => {
    const compatibility = crop.compatibility[state.environment];
    const button = document.createElement("button");
    button.type = "button";
    button.className = `crop-card${crop.id === state.cropId ? " active" : ""}`;
    button.dataset.crop = crop.id;
    button.innerHTML = `
      <div class="crop-card-visual">
        <span class="crop-silhouette ${crop.id}"></span>
      </div>
      <h3>${crop.name}</h3>
      <small>${crop.scientific}</small>
      <div class="crop-card-meta">
        <span>${crop.cycle} DIAS</span>
        <span><strong>${compatibility}%</strong> COMPAT.</span>
      </div>
    `;
    button.addEventListener("click", () => {
      const previousCrop = currentCrop().name;
      resetLunaControlState();
      state.cropId = crop.id;
      state.day = Math.min(state.day, crop.cycle);
      if (state.telemetryMode === "simulation") resetHabitatSimulation(state.day);
      renderCropCards(filter);
      renderCropDetails();
      updateSimulationUI();
      updateAiContext();
      addLog("info", "SEED VAULT", `Cultivo alterado de ${previousCrop} para ${crop.name}.`);
      playTone(560);
    });
    elements.cropGrid.append(button);
  });
}

function renderCropDetails() {
  const crop = currentCrop();
  const environment = currentEnvironment();
  const compatibility = crop.compatibility[state.environment];

  elements.selectedCropName.textContent = crop.name;
  elements.selectedCropScientific.textContent = crop.scientific;
  elements.cropIllustration.className = `crop-illustration ${crop.id}`;
  elements.cropGermination.textContent = crop.germination;
  elements.cropCycle.textContent = `${crop.cycle} dias`;
  elements.cropWater.textContent = crop.water;
  elements.cropTemp.textContent = crop.temp;
  elements.compatValue.textContent = `${compatibility}%`;
  elements.compatFill.style.width = `${compatibility}%`;
  elements.compatReason.textContent = crop.reason;
  if (crop.validated && state.environment === "moon") {
    $("#projectionLabel").textContent = "QUALIDADE DO MODELO";
    elements.successValue.textContent = `R² ${formatNumber(apollo17Protocol.model.r2, 3)}`;
    $("#projectionMeta").textContent =
      `MAE ${formatNumber(apollo17Protocol.model.mae, 3)} MM / INT.90 A17 ±${formatNumber(apollo17Protocol.model.conformal90Mm, 2)}`;
  } else {
    $("#projectionLabel").textContent = "SUCESSO PREVISTO";
    elements.successValue.textContent = `${formatNumber(
      crop.success * (0.82 + compatibility / 500),
    )}%`;
    $("#projectionMeta").textContent = "CONFIANÇA SIMULADA";
  }
  elements.cropModelBadge.textContent = isApollo17Mode(crop)
    ? "MODELO VALIDADO / APOLLO 17"
    : crop.validated
      ? "FORA DO DOMINIO DO MODELO"
      : "MODELO ESTIMADO";
  elements.cropModelBadge.classList.toggle("validated", isApollo17Mode(crop));
  elements.activeCropLabel.textContent = crop.name.toUpperCase();
  elements.dayRange.max = crop.cycle;
  elements.dayRange.step = "0.001";
  elements.dayRange.value = state.day;

  if (state.environment !== "moon" && crop.validated) {
    elements.compatReason.textContent =
      `Os dados experimentais desta cultura cobrem a Lua; ${environment.name} permanece conceitual.`;
  }

  drawSuccessChart();
}

function growthProgress(day, cycle, shape = 1.55, crop = currentCrop()) {
  if (isApollo17Mode(crop)) return apollo17GrowthAt(day).progress;
  const normalized = clamp(day / cycle, 0, 1);
  return 100 / (1 + Math.exp(-8 * (Math.pow(normalized, shape) - 0.47)));
}

function stageForDay(day, cycle, crop = currentCrop()) {
  if (isApollo17Mode(crop)) {
    if (day <= 1) return 0;
    if (day <= 3) return 1;
    if (day <= 14) return 2;
    return 3;
  }
  const progress = day / cycle;
  if (progress <= 0.14) return 0;
  if (progress <= 0.52) return 1;
  if (progress <= 0.86) return 2;
  return 3;
}

function updateStageDefinitions() {
  const crop = currentCrop();
  const validated = isApollo17Mode(crop);
  const definitions = validated
    ? [
        ["DIA 00–01", "Plantio / Imbibição"],
        ["DIA 02–03", "Germinação"],
        ["DIA 04–14", "Expansão foliar"],
        ["DIA 15–20", "Roseta / estresse"],
      ]
    : [
        [`DIA 00–${Math.max(2, Math.round(crop.cycle * 0.14))}`, "Germinação"],
        [`DIA ${Math.max(3, Math.round(crop.cycle * 0.14) + 1)}–${Math.round(crop.cycle * 0.52)}`, "Crescimento"],
        [`DIA ${Math.round(crop.cycle * 0.52) + 1}–${Math.round(crop.cycle * 0.86)}`, "Desenvolvimento"],
        [`DIA ${Math.round(crop.cycle * 0.86) + 1}–${crop.cycle}`, "Colheita"],
      ];
  definitions.forEach(([range, name], index) => {
    $(`#stageRange${index}`).textContent = range;
    $(`#stageName${index}`).textContent = name;
  });
}

function updateSimulationUI(options = {}) {
  const { charts = true, telemetry = true } = options;
  const crop = currentCrop();
  state.day = clamp(state.day, 0, crop.cycle);
  elements.dayRange.value = state.day;
  state.telemetry = calculateTelemetry();

  const totalSeconds = Math.round(state.day * 86400);
  const elapsedDays = Math.floor(totalSeconds / 86400);
  const elapsedHours = Math.floor((totalSeconds % 86400) / 3600);
  const elapsedMinutes = Math.floor((totalSeconds % 3600) / 60);
  const elapsedSeconds = totalSeconds % 60;
  $("#cycleDays").textContent = String(elapsedDays).padStart(2, "0");
  $("#cycleHours").textContent = String(elapsedHours).padStart(2, "0");
  $("#cycleMinutes").textContent = String(elapsedMinutes).padStart(2, "0");
  $("#cycleSeconds").textContent = String(elapsedSeconds).padStart(2, "0");
  const remainingDays = Math.max(0, crop.cycle - state.day);
  $("#harvestEstimate").textContent = state.day >= crop.cycle
    ? (isApollo17Mode(crop) ? "FIM DA JANELA MODELADA" : "PRONTO PARA COLHEITA")
    : `${isApollo17Mode(crop) ? "JANELA FINAL" : "COLHEITA"} EM ${formatNumber(remainingDays, 1)} DIAS`;

  const progress = state.telemetry.growth;
  const apolloGrowth = isApollo17Mode(crop) ? apollo17GrowthAt(state.day) : null;
  const actualDelta = state.telemetry.growthVsPredictedPct == null
    ? (state.biologicalFactor - 1) * 100
    : state.telemetry.growthVsPredictedPct - 100;
  $("#growthDelta").textContent = actualDelta == null
    ? "N/D"
    : `${actualDelta >= 0 ? "+" : ""}${formatNumber(actualDelta)}%`;
  $("#growthDelta").style.color = actualDelta == null
    ? "var(--muted)"
    : actualDelta >= 0 ? "var(--green)" : "var(--amber)";
  const visualGrowth = isApollo17Mode(crop)
    ? progress / 100
    : Math.max(progress / 100, Math.pow(clamp(state.day / crop.cycle, 0, 1), 0.72));
  state.plantRenderer?.setGrowth(visualGrowth, crop.id, state.day, {
    validated: isApollo17Mode(crop),
    stress: Math.max(
      isApollo17Mode(crop)
        ? apollo17Protocol.stressIndexDay20 * clamp(state.day / crop.cycle, 0, 1)
        : 8,
      finiteNumber(state.telemetry.radiationMetabolismStressIndex, 0) * 100,
      Math.max(0, 90 - finiteNumber(state.telemetry.growthVsPredictedPct, 100)),
    ),
    hydration: state.telemetry.soilMoisture ?? 60,
  });

  if (apolloGrowth) {
    const scenarioDiameter = apolloGrowth.predicted == null
      ? null
      : apolloGrowth.predicted * state.biologicalFactor;
    const uncertainty = apollo17Protocol.model.conformal90Mm *
      Math.max(1, state.telemetry.suitability.uncertaintyMultiplier);
    $("#plantModelBadge").innerHTML = "<i></i> APOLLO 17 + CENARIO FISICO";
    $("#plantGrowthMetric").innerHTML = apolloGrowth.predicted == null
      ? `<small>FASE BIOLOGICA</small><strong>${apollo17Protocol.development[Math.floor(state.day)].phase.replaceAll("_", " ")}</strong>`
      : `<small>DIAMETRO DO CENARIO</small><strong>${formatNumber(scenarioDiameter, 2)} ± ${formatNumber(uncertainty, 2)} mm</strong>`;
    $("#actualLegend").textContent = "Cenario fisico-biologico";
    $("#predictedLegend").textContent = "Baseline experimental RF";
  } else {
    $("#plantModelBadge").innerHTML = "<i></i> GEMEO BOTANICO ESTIMADO";
    $("#plantGrowthMetric").innerHTML =
      `<small>DESENVOLVIMENTO ESTIMADO</small><strong>${formatNumber(progress, 1)}%</strong>`;
    $("#actualLegend").textContent = "Cenario fisico-biologico";
    $("#predictedLegend").textContent = "Curva agronomica base";
  }

  updateStageDefinitions();
  const currentStage = stageForDay(state.day, crop.cycle, crop);
  $$(".stage").forEach((stage, index) => {
    stage.classList.toggle("complete", index < currentStage);
    stage.classList.toggle("active", index === currentStage);
  });

  if (charts) drawGrowthChart();
  if (telemetry) updateTelemetry(true);
  updateAiContext();
  updateAiDiagnostics();
}

function setSimulationDay(day) {
  const nextDay = clamp(day, 0, currentCrop().cycle);
  const deltaDays = nextDay - state.day;
  if (deltaDays < 0) {
    if (state.telemetryMode === "simulation") {
      resetHabitatSimulation(nextDay);
    } else {
      const suitability = core.agronomicSuitability(
        activeTelemetrySource(),
        currentAgronomicContext(),
      );
      state.biologyElapsedDays = nextDay;
      state.biologyAccumulatedSuitability = suitability.suitability * nextDay;
      state.biologicalFactor = 0.55 + suitability.suitability * 0.45;
    }
  } else {
    advanceModels(deltaDays);
  }
  state.day = nextDay;
  syncHabitatFromIntegratedDataset(nextDay);
  updateSimulationUI();
}

const SIMULATION_DAYS_PER_SECOND = 0.18;

function simulationFrame(timestamp) {
  if (!state.playing) return;
  if (!state.playLastTimestamp) state.playLastTimestamp = timestamp;
  const deltaSeconds = Math.min((timestamp - state.playLastTimestamp) / 1000, 0.12);
  state.playLastTimestamp = timestamp;
  const deltaDays = deltaSeconds * SIMULATION_DAYS_PER_SECOND * state.simulationSpeed;
  state.day += deltaDays;
  advanceModels(deltaDays);
  syncHabitatFromIntegratedDataset(state.day);

  if (state.day >= currentCrop().cycle) {
    state.day = currentCrop().cycle;
    updateSimulationUI();
    toggleSimulation();
    addLog("success", "BIOLOGICAL CLOCK", `${currentCrop().name} atingiu o limite do ciclo modelado.`);
    showToast(
      "Ciclo concluído",
      isApollo17Mode() ? "A simulação atingiu o dia 20, limite científico do modelo." :
        `${currentCrop().name} atingiu a janela de colheita.`,
    );
    return;
  }

  const redrawCharts = timestamp - state.lastSimulationRender >= 110;
  updateSimulationUI({ charts: redrawCharts, telemetry: false });
  if (redrawCharts) state.lastSimulationRender = timestamp;
  state.playTimer = window.requestAnimationFrame(simulationFrame);
}

function toggleSimulation() {
  state.playing = !state.playing;
  const button = $("#playSimulation");
  button.innerHTML = state.playing
    ? '<span class="pause-symbol">Ⅱ</span> PAUSAR MISSÃO'
    : '<span class="play-symbol"></span> EVOLUIR MISSÃO';

  if (state.playing) {
    state.playLastTimestamp = 0;
    state.lastSimulationRender = 0;
    state.playTimer = window.requestAnimationFrame(simulationFrame);
  } else {
    window.cancelAnimationFrame(state.playTimer);
    state.playLastTimestamp = 0;
    updateSimulationUI();
  }
}

function prepareCanvas(canvas) {
  const ratio = Math.min(window.devicePixelRatio || 1, 2);
  const rect = canvas.getBoundingClientRect();
  const width = Math.max(1, rect.width);
  const height = Math.max(1, rect.height);
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  const context = canvas.getContext("2d");
  context.setTransform(ratio, 0, 0, ratio, 0, 0);
  return { context, width, height };
}

function drawGrid(context, width, height, columns = 6, rows = 4) {
  context.strokeStyle = "rgba(120, 184, 220, 0.10)";
  context.lineWidth = 1;
  for (let column = 0; column <= columns; column += 1) {
    const x = (width / columns) * column;
    context.beginPath();
    context.moveTo(x, 0);
    context.lineTo(x, height);
    context.stroke();
  }
  for (let row = 0; row <= rows; row += 1) {
    const y = (height / rows) * row;
    context.beginPath();
    context.moveTo(0, y);
    context.lineTo(width, y);
    context.stroke();
  }
}

function drawLine(context, points, color, width, height, dashed = false, fill = false) {
  if (!points.length) return;
  const validValues = points.filter(Number.isFinite);
  if (!validValues.length) return;
  const max = Math.max(...validValues, 100);
  const coordinates = points.map((point, index) => ({
    x: (index / Math.max(points.length - 1, 1)) * width,
    y: Number.isFinite(point) ? height - (point / max) * (height - 18) - 7 : null,
  }));

  context.save();
  context.strokeStyle = color;
  context.lineWidth = 2;
  context.shadowBlur = 10;
  context.shadowColor = color;
  context.setLineDash(dashed ? [5, 5] : []);
  context.beginPath();
  let drawing = false;
  coordinates.forEach((point) => {
    if (point.y == null) {
      drawing = false;
      return;
    }
    if (!drawing) context.moveTo(point.x, point.y);
    else context.lineTo(point.x, point.y);
    drawing = true;
  });
  context.stroke();
  context.restore();

  if (fill) {
    const segments = [];
    let segment = [];
    coordinates.forEach((point) => {
      if (point.y == null) {
        if (segment.length) segments.push(segment);
        segment = [];
      } else {
        segment.push(point);
      }
    });
    if (segment.length) segments.push(segment);
    const gradient = context.createLinearGradient(0, 0, 0, height);
    gradient.addColorStop(0, "rgba(85, 245, 163, 0.20)");
    gradient.addColorStop(1, "rgba(85, 245, 163, 0)");
    context.fillStyle = gradient;
    segments.forEach((pointsInSegment) => {
      context.beginPath();
      context.moveTo(pointsInSegment[0].x, height);
      pointsInSegment.forEach((point) => context.lineTo(point.x, point.y));
      context.lineTo(pointsInSegment.at(-1).x, height);
      context.closePath();
      context.fill();
    });
  }
}

function drawObservedBand(context, lower, upper, width, height) {
  const coordinates = lower.map((value, index) => ({
    x: (index / Math.max(lower.length - 1, 1)) * width,
    lower: Number.isFinite(value) ? height - (value / 100) * (height - 18) - 7 : null,
    upper: Number.isFinite(upper[index]) ? height - (upper[index] / 100) * (height - 18) - 7 : null,
  })).filter((point) => point.lower != null && point.upper != null);
  if (coordinates.length < 2) return;
  context.save();
  context.fillStyle = "rgba(85, 245, 163, 0.07)";
  context.beginPath();
  coordinates.forEach((point, index) => {
    if (index === 0) context.moveTo(point.x, point.upper);
    else context.lineTo(point.x, point.upper);
  });
  [...coordinates].reverse().forEach((point) => context.lineTo(point.x, point.lower));
  context.closePath();
  context.fill();
  context.restore();
}

function drawGrowthChart() {
  const canvas = elements.growthChart;
  if (!canvas.offsetParent) return;
  const { context, width, height } = prepareCanvas(canvas);
  context.clearRect(0, 0, width, height);
  drawGrid(context, width, height, 7, 4);

  const crop = currentCrop();
  let predicted = [];
  let actual = [];
  if (isApollo17Mode(crop)) {
    predicted = apollo17Protocol.development.map((point) =>
      point.predicted == null ? null : point.predicted / apollo17Protocol.maxPredictedDiameter * 100);
    actual = apollo17Protocol.development.map((point) =>
      point.day <= state.day && point.predicted != null
        ? point.predicted / apollo17Protocol.maxPredictedDiameter * 100 * state.biologicalFactor
        : null);
    const lower = apollo17Protocol.development.map((point) =>
      point.day <= state.day && point.min != null
        ? point.min / apollo17Protocol.maxPredictedDiameter * 100
        : null);
    const upper = apollo17Protocol.development.map((point) =>
      point.day <= state.day && point.max != null
        ? point.max / apollo17Protocol.maxPredictedDiameter * 100
        : null);
    drawObservedBand(context, lower, upper, width, height);
  } else {
    for (let day = 0; day <= crop.cycle; day += 1) {
      const prediction = growthProgress(day, crop.cycle, 1.55, crop);
      predicted.push(prediction);
      actual.push(day <= state.day ? clamp(prediction * state.biologicalFactor, 0, 100) : null);
    }
  }

  drawLine(context, predicted, "#62d6ff", width, height, true, false);
  drawLine(context, actual, "#55f5a3", width, height, false, true);

  const cursorX = (state.day / Math.max(crop.cycle, 1)) * width;
  context.strokeStyle = "rgba(255, 255, 255, .22)";
  context.setLineDash([2, 4]);
  context.beginPath();
  context.moveTo(cursorX, 2);
  context.lineTo(cursorX, height - 12);
  context.stroke();
  context.setLineDash([]);

  context.fillStyle = "rgba(162, 190, 209, .7)";
  context.font = "8px Cascadia Code, monospace";
  context.fillText("0", 3, height - 4);
  context.fillText(`${crop.cycle} DIAS`, width - 48, height - 4);
  if (isApollo17Mode(crop)) {
    context.fillText("FAIXA = VARIACAO OBSERVADA / LINHA VERDE = CENARIO", 8, 12);
  }
}

function drawSuccessChart() {
  const canvas = elements.successChart;
  if (!canvas.offsetParent) return;
  const { context, width, height } = prepareCanvas(canvas);
  context.clearRect(0, 0, width, height);
  drawGrid(context, width, height, 7, 2);
  const crop = currentCrop();
  const compatibility = crop.compatibility[state.environment];
  const points = isApollo17Mode(crop)
    ? apollo17Protocol.development.map((point, index) =>
        point.predicted == null
          ? [2, 5, 10, 17][index]
          : point.predicted / apollo17Protocol.maxPredictedDiameter * 100)
    : Array.from({ length: 18 }, (_, index) =>
        clamp(crop.success * 0.73 + compatibility * 0.16 + index * 0.54 + Math.sin(index) * 1.3, 45, 99));
  drawLine(context, points, "#55f5a3", width, height, false, true);
}

function missionMetricPoints(metric) {
  const config = {
    temperature: { color: "#55f5a3", fallback: state.telemetry.temperature },
    humidity: { color: "#62d6ff", fallback: state.telemetry.humidity },
    oxygen: { color: "#438cff", fallback: state.telemetry.oxygenPct },
  }[metric];
  let values = state.telemetryHistory
    .map((point) => point[metric])
    .filter((value) => Number.isFinite(value));
  if (!values.length && Number.isFinite(config.fallback)) values = [config.fallback];
  if (values.length === 1) values = [values[0], values[0]];
  const minimum = values.length ? Math.min(...values) : 0;
  const maximum = values.length ? Math.max(...values) : 1;
  const padding = Math.max((maximum - minimum) * 0.15, 0.25);
  return {
    ...config,
    values,
    min: minimum - padding,
    max: maximum + padding,
  };
}

function drawMissionChart() {
  const canvas = elements.missionChart;
  if (!canvas.offsetParent) return;
  const { context, width, height } = prepareCanvas(canvas);
  context.clearRect(0, 0, width, height);
  drawGrid(context, width, height, 8, 5);

  const metric = missionMetricPoints(state.chartMetric);
  const range = Math.max(metric.max - metric.min, 0.001);
  const normalized = metric.values.map((value) =>
    ((value - metric.min) / range) * 78 + 12);
  drawLine(context, normalized, metric.color, width, height - 18, false, true);

  context.fillStyle = "rgba(150, 184, 205, .66)";
  context.font = "8px Cascadia Code, monospace";
  ["INICIO", "25%", "50%", "75%", "AGORA"].forEach((label, index) => {
    context.fillText(label, (width / 4) * index - (index === 4 ? 28 : 0), height - 3);
  });
  if (!metric.values.length) {
    context.fillStyle = "rgba(162, 190, 209, .7)";
    context.fillText("SEM SENSOR DISPONIVEL", 12, 22);
  }
}

function renderMissionClock() {
  const seconds = state.missionSeconds;
  const days = Math.floor(seconds / 86400);
  const hours = Math.floor((seconds % 86400) / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  const remainder = seconds % 60;
  $("#missionClock").textContent =
    `${String(days).padStart(3, "0")}:${String(hours).padStart(2, "0")}:` +
    `${String(minutes).padStart(2, "0")}:${String(remainder).padStart(2, "0")}`;
}

function updateAiContext() {
  elements.aiContext.textContent =
    `${currentEnvironment().name} / ${currentCrop().shortName} / Dia ${state.day}`;
}

function aiAssessment() {
  const assessment = state.telemetry.assessment ||
    core.assessTelemetry(activeTelemetrySource(), currentAgronomicContext());
  return {
    ...assessment,
    risk: assessment.risk === "NORMAL" ? "BAIXO" : assessment.risk,
    riskScore: assessment.critical * 50 + assessment.attention * 20,
    actions: assessment.recommendations.filter((item) => item.status !== "monitoring").length,
    reasons: Object.entries(assessment.statuses)
      .filter(([, status]) => status.level !== "NORMAL" && status.level !== "UNAVAILABLE")
      .map(([metric, status]) => `${status.guardrail?.label || metric} fora do guardrail`),
  };
}

function telemetryValue(metric) {
  return Number(state.telemetry[metric] ?? 0);
}

function formatRecommendationValue(metric, value) {
  const units = {
    soilMoisture: "%",
    temperature: " °C",
    humidity: "%",
    ppfd: " umol/m2/s",
    pressure: " hPa",
    co2Ppm: " ppm",
    oxygenPct: "%",
    externalRadiationMsvDay: " mSv/d",
    internalDoseMsvDay: " mSv/d",
    radiationTransmissionPct: "%",
    dustIndex: "",
    waterTransportIndex: "",
    nutrientTransportIndex: "",
    growthVsPredictedPct: "%",
  };
  if (value == null || !Number.isFinite(Number(value))) return "N/D";
  const digits = metric === "pressure" ? 0 : 1;
  return `${formatNumber(value, digits)}${units[metric] || ""}`;
}

function resetLunaControlState() {
  state.lunaRecommendation = null;
  state.appliedRecommendationIds = [];
  state.pendingHardwareRecommendation = null;
  Object.keys(state.controlEffects).forEach((effect) => {
    state.controlEffects[effect] = 0;
  });
}

function buildLunaRecommendation() {
  const assessment = core.assessTelemetry(
    state.telemetry,
    currentAgronomicContext(),
  );
  const alreadyApplied = new Set(state.appliedRecommendationIds);
  const recommendation = assessment.recommendations.find(
    (item) => !alreadyApplied.has(item.id),
  ) || assessment.recommendations[0];
  return { ...recommendation };
}

function renderLunaRecommendation() {
  const recommendation = state.lunaRecommendation;
  if (!recommendation) return;
  const card = $("#aiRecommendationCard");
  const button = $("#applyAiRecommendation");
  const applied = recommendation.status === "applied";
  const awaitingAck = recommendation.status === "awaiting_ack";
  const awaiting = recommendation.status === "awaiting_telemetry";
  const monitoring = recommendation.status === "monitoring";
  card.classList.toggle("applied", applied || awaitingAck || awaiting || monitoring);
  $("#aiRecommendationType").textContent = applied
    ? "AÇÃO EXECUTADA / MONITORAMENTO"
    : awaitingAck
      ? "COMANDO ENVIADO / AGUARDANDO ACK"
    : awaiting
      ? "COMANDO ENVIADO / AGUARDANDO SENSOR"
    : recommendation.category;
  $("#aiRecommendationTitle").textContent = recommendation.title;
  $("#aiRecommendationImpact").textContent = recommendation.description;
  $("#aiRecommendationBefore").textContent =
    formatRecommendationValue(recommendation.metric, recommendation.before);
  $("#aiRecommendationAfter").textContent =
    formatRecommendationValue(
      recommendation.metric,
      applied ? recommendation.actualAfter : recommendation.target,
    );
  $("#aiRecommendationProgress").style.width = `${recommendation.confidence}%`;
  $("#aiRecommendationConfidence").textContent = applied
    ? `Aplicada com ${recommendation.confidence}% de confianca / telemetria recalculada`
    : awaitingAck
      ? "Comando transmitido; aguardando confirmacao explicita do firmware"
    : awaiting
      ? "Comando aceito; efeito ainda nao confirmado pela telemetria"
    : `${recommendation.confidence}% de confiança do motor de decisão`;
  $("#aiRecommendationEvidence").textContent = recommendation.evidence || "Guardrails SpaceFarm Box";
  $("#aiRecommendationSafety").textContent = recommendation.safety || "Reavaliacao apos a acao";
  button.disabled = monitoring || awaitingAck || awaiting;
  button.textContent = monitoring
    ? "SISTEMA ESTÁVEL / SEM AÇÃO"
    : awaitingAck
      ? "AGUARDANDO ACK DO ESP32"
    : awaiting
      ? "AGUARDANDO NOVO PACOTE ESP32"
    : applied
      ? "CALCULAR PRÓXIMA AÇÃO"
      : state.telemetryMode === "hardware"
        ? "ENVIAR AO ESP32"
        : recommendation.action
          ? "APLICAR AO HABITAT"
          : "REGISTRAR ORIENTAÇÃO";
}

function refreshLunaRecommendation(force = false) {
  if (!force && state.lunaRecommendation) {
    renderLunaRecommendation();
    return;
  }
  state.lunaRecommendation = buildLunaRecommendation();
  renderLunaRecommendation();
  updateAiDiagnostics();
}

function highlightTelemetryMetric(elementId) {
  const card = $(`#${elementId}`)?.closest(".metric-card");
  if (!card) return;
  card.classList.remove("ai-updated");
  window.requestAnimationFrame(() => card.classList.add("ai-updated"));
  window.setTimeout(() => card.classList.remove("ai-updated"), 1400);
}

function executeSimulationAction(recommendation) {
  state.habitat = core.applyHabitatRecommendation(state.habitat, recommendation, {
    environmentId: state.environment,
    photoperiodHours: 16,
  });
}

async function applyLunaRecommendation() {
  const recommendation = state.lunaRecommendation;
  if (!recommendation || recommendation.status === "monitoring") return;
  if (recommendation.status === "applied") {
    refreshLunaRecommendation(true);
    appendAiMessage("luna", "Recalculei as prioridades usando a telemetria após a última intervenção.");
    return;
  }

  const beforeSnapshot = { ...state.telemetry };
  if (state.telemetryMode === "hardware") {
    if (!state.espConnected || !state.espBridge) {
      showToast("ESP32 desconectado", "Conecte a box antes de enviar a intervencao.");
      return;
    }
    if (!recommendation.hardwareCommand) {
      appendAiMessage(
        "luna",
        `${recommendation.title} foi bloqueada no hardware: ${recommendation.safety}`,
      );
      addLog("warning", "LUNA AI / SAFETY", `Acao bloqueada: ${recommendation.title}.`);
      return;
    }
    try {
      await state.espBridge.send(recommendation.hardwareCommand);
      recommendation.status = "awaiting_ack";
      recommendation.sentAt = new Date().toISOString();
      state.pendingHardwareRecommendation = recommendation;
      renderLunaRecommendation();
      appendAiMessage(
        "luna",
        `Enviei ${recommendation.hardwareCommand}. Vou aguardar o ACK do firmware e depois confirmar o atuador pela telemetria.`,
      );
      addLog("info", "LUNA AI / ESP32", `Comando enviado: ${recommendation.hardwareCommand}.`, {
        recommendationId: recommendation.id,
      });
      return;
    } catch (error) {
      showToast("Falha no comando", error.message);
      addLog("critical", "ESP32 LINK", error.message);
      return;
    }
  }

  executeSimulationAction(recommendation);
  if (!state.appliedRecommendationIds.includes(recommendation.id)) {
    state.appliedRecommendationIds.push(recommendation.id);
  }
  updateTelemetry(true);
  updateSimulationUI({ charts: false, telemetry: false });
  recommendation.status = "applied";
  recommendation.actualAfter = telemetryValue(recommendation.metric);
  recommendation.appliedAt = new Date().toISOString();
  renderLunaRecommendation();
  updateAiDiagnostics();
  highlightTelemetryMetric(recommendation.affectedElement);

  const beforeText = formatRecommendationValue(
    recommendation.metric,
    beforeSnapshot[recommendation.metric],
  );
  const afterText = formatRecommendationValue(
    recommendation.metric,
    recommendation.actualAfter,
  );
  appendAiMessage(
    "luna",
    `${recommendation.title} aplicada. ${beforeText} → ${afterText}. ` +
      "A telemetria e o diagnóstico foram recalculados; continuarei monitorando a resposta.",
  );
  addLog(
    "success",
    "LUNA AI / CONTROL",
    `${recommendation.title}: ${beforeText} -> ${afterText}.`,
    {
      recommendationId: recommendation.id,
      before: beforeSnapshot,
      after: { ...state.telemetry },
      action: recommendation.action,
      evidence: recommendation.evidence,
      safety: recommendation.safety,
    },
  );
  showToast("Intervenção executada", `${recommendation.title}: ${beforeText} → ${afterText}.`);
  playTone(820, 0.12);
}

function updateAiDiagnostics() {
  if (!$("#aiRisk") || !state.telemetry.temperature) return;
  const assessment = aiAssessment();
  $("#aiRisk").textContent = assessment.risk;
  $("#aiRisk").style.color =
    assessment.risk === "BAIXO" ? "var(--green)" :
      assessment.risk === "ATENCAO" ? "var(--amber)" : "var(--red)";
  $("#aiConfidence").textContent = `${assessment.confidence}%`;
  const pendingActions = state.lunaRecommendation?.status === "applied" ||
    state.lunaRecommendation?.status === "monitoring"
    ? 0
    : assessment.actions;
  $("#aiActionQueue").textContent = String(pendingActions).padStart(2, "0");
}

function setLunaMode(mode) {
  state.lunaMode = mode;
  elements.aiDrawer.classList.toggle("thinking", mode === "thinking");
  elements.aiDrawer.classList.toggle("speaking", mode === "speaking");
  const labels = {
    idle: `Online / ${state.telemetry.assessment?.availableMetrics || 0} variaveis avaliadas`,
    thinking: "Correlacionando telemetria e modelo biologico...",
    speaking: "Resposta preditiva pronta",
  };
  $("#lunaStateLabel").textContent = labels[mode] || labels.idle;
}

function setupLunaWaveform() {
  const canvas = $("#lunaWaveform");
  if (!canvas) return;
  const context = canvas.getContext("2d");
  let width = 1;
  let height = 1;

  function resize() {
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    const rect = canvas.getBoundingClientRect();
    width = Math.max(1, rect.width);
    height = Math.max(1, rect.height);
    canvas.width = width * ratio;
    canvas.height = height * ratio;
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
  }

  function draw(time) {
    context.clearRect(0, 0, width, height);
    const amplitude = state.lunaMode === "thinking" ? 18 : state.lunaMode === "speaking" ? 14 : 7;
    const speed = state.lunaMode === "thinking" ? 0.006 : 0.0025;
    const center = height / 2;
    const gradient = context.createLinearGradient(0, 0, width, 0);
    gradient.addColorStop(0, "rgba(98, 214, 255, 0)");
    gradient.addColorStop(0.3, "rgba(98, 214, 255, 0.9)");
    gradient.addColorStop(0.7, "rgba(85, 245, 163, 0.9)");
    gradient.addColorStop(1, "rgba(85, 245, 163, 0)");
    context.strokeStyle = gradient;
    context.lineWidth = 1.4;
    context.shadowBlur = 9;
    context.shadowColor = state.lunaMode === "thinking" ? "#55f5a3" : "#62d6ff";
    context.beginPath();
    for (let x = 0; x <= width; x += 3) {
      const envelope = Math.sin((x / width) * Math.PI);
      const wave =
        Math.sin(x * 0.055 + time * speed) * 0.55 +
        Math.sin(x * 0.12 - time * speed * 1.7) * 0.25 +
        Math.sin(x * 0.018 + time * speed * 0.6) * 0.2;
      const y = center + wave * amplitude * envelope;
      if (x === 0) context.moveTo(x, y);
      else context.lineTo(x, y);
    }
    context.stroke();
    context.shadowBlur = 0;
    window.requestAnimationFrame(draw);
  }

  resize();
  window.addEventListener("resize", resize);
  window.requestAnimationFrame(draw);
}

function openAi() {
  if (!state.lunaRecommendation || state.lunaRecommendation.status === "pending") {
    refreshLunaRecommendation(true);
  } else {
    renderLunaRecommendation();
  }
  elements.aiDrawer.classList.add("open");
  elements.aiDrawer.setAttribute("aria-hidden", "false");
  $("#aiInput").focus();
  playTone(680, 0.1);
}

function closeAi() {
  elements.aiDrawer.classList.remove("open");
  elements.aiDrawer.setAttribute("aria-hidden", "true");
}

function updateEspConnectionUi() {
  const stateLabel = $("#espConnectionState");
  stateLabel.classList.toggle("connected", state.espConnected);
  stateLabel.innerHTML = `<i></i> ${state.espConnected ? "CONECTADO" : "DESCONECTADO"}`;
  $("#connectEsp32Control").disabled = state.espConnected;
  $("#disconnectEsp32").disabled = !state.espConnected;
  $$("[data-esp-command]").forEach((button) => {
    button.disabled = !state.espConnected;
  });
  updateTelemetrySourceDisplay(state.telemetry);
}

function confirmPendingHardwareRecommendation() {
  const recommendation = state.pendingHardwareRecommendation;
  if (!recommendation?.acknowledgedAt) return;
  const actuator = recommendation.action?.actuator;
  const expectedState = recommendation.action?.value;
  if (!actuator || state.espTelemetry?.actuators?.[actuator] !== expectedState) {
    return;
  }
  recommendation.status = "applied";
  recommendation.actualAfter = telemetryValue(recommendation.metric);
  recommendation.appliedAt = new Date().toISOString();
  if (!state.appliedRecommendationIds.includes(recommendation.id)) {
    state.appliedRecommendationIds.push(recommendation.id);
  }
  state.pendingHardwareRecommendation = null;
  state.lunaRecommendation = recommendation;
  renderLunaRecommendation();
  appendAiMessage(
    "luna",
    `Recebi telemetria apos ${recommendation.hardwareCommand}. O novo valor e ` +
      `${formatRecommendationValue(recommendation.metric, recommendation.actualAfter)}; continuarei avaliando a tendencia.`,
  );
  addLog("success", "LUNA AI / ESP32", "Pacote pos-comando recebido.", {
    recommendationId: recommendation.id,
    command: recommendation.hardwareCommand,
    after: { ...state.telemetry },
  });
}

function handleEspCommandAck(payload) {
  const command = String(payload.comando || "");
  const accepted = payload.status === "ACEITO";
  addLog(
    accepted ? "success" : "warning",
    "ESP32 ACK",
    `${command || "Comando sem identificacao"}: ${payload.status || "STATUS_AUSENTE"}.`,
    payload,
  );

  const recommendation = state.pendingHardwareRecommendation;
  if (!recommendation || recommendation.hardwareCommand !== command) {
    showToast(
      accepted ? "Comando confirmado" : "Comando rejeitado",
      payload.mensagem || command,
    );
    return;
  }

  if (!accepted) {
    recommendation.status = "pending";
    state.pendingHardwareRecommendation = null;
    renderLunaRecommendation();
    showToast("Intervencao rejeitada", payload.mensagem || command);
    return;
  }

  recommendation.status = "awaiting_telemetry";
  recommendation.acknowledgedAt = new Date().toISOString();
  recommendation.commandAck = payload;
  renderLunaRecommendation();
}

function handleEspTelemetry(payload) {
  try {
    const hadPendingRecommendation = Boolean(state.pendingHardwareRecommendation);
    state.espTelemetry = core.normalizeEspTelemetry(payload, {
      substrateId: state.substrateId,
      reservoir: state.habitat.reservoir,
    });
    state.telemetryMode = "hardware";
    state.espLastPacketAt = new Date().toISOString();
    if (Number.isFinite(state.espTelemetry.day) && state.espTelemetry.day >= 0) {
      state.day = clamp(state.espTelemetry.day, 0, currentCrop().cycle);
    }
    if (state.espTelemetry.substrateId) state.substrateId = state.espTelemetry.substrateId;
    $("#espFirmwareVersion").textContent =
      payload.firmware_version || "SPACEFARM BOX ESP32 / LEGACY";
    updateTelemetry(true);
    updateSimulationUI({ charts: true, telemetry: false });
    confirmPendingHardwareRecommendation();
    if (!hadPendingRecommendation) refreshLunaRecommendation(true);
  } catch (error) {
    addLog("critical", "ESP32 LINK", `Pacote rejeitado: ${error.message}`);
  }
}

async function connectEsp32() {
  if (state.espConnected) return;
  if (!core.EspSerialBridge.supported()) {
    showToast(
      "Web Serial indisponivel",
      "Use Chrome ou Edge em localhost/HTTPS para conectar a porta USB.",
    );
    return;
  }
  state.espBridge = new core.EspSerialBridge({
    baudRate: 115200,
    onTelemetry: handleEspTelemetry,
    onCommandAck: handleEspCommandAck,
    onStatus: ({ connected }) => {
      state.espConnected = connected;
      updateEspConnectionUi();
    },
    onError: (error) => {
      addLog("critical", "ESP32 LINK", error.message);
      showToast("Erro de telemetria", error.message);
    },
  });
  try {
    await state.espBridge.connect();
    state.espConnected = true;
    updateEspConnectionUi();
    await state.espBridge.send("STATUS");
    addLog("success", "ESP32 LINK", "Porta serial conectada em 115200 baud.");
  } catch (error) {
    state.espConnected = false;
    updateEspConnectionUi();
    showToast("Conexao cancelada", error.message);
  }
}

async function disconnectEsp32() {
  if (state.espBridge) await state.espBridge.disconnect();
  state.espConnected = false;
  state.telemetryMode = "simulation";
  state.espTelemetry = null;
  state.pendingHardwareRecommendation = null;
  updateEspConnectionUi();
  updateTelemetry(true);
  refreshLunaRecommendation(true);
  addLog("info", "ESP32 LINK", "Porta serial desconectada; modelo fisico retomado.");
}

async function sendEspCommand(command) {
  if (!state.espConnected || !state.espBridge) return;
  if (!window.confirm(`Enviar "${command}" para a SpaceFarm Box?`)) return;
  try {
    await state.espBridge.send(command);
    addLog("info", "ESP32 CONTROL", `Comando manual enviado: ${command}.`);
    showToast("Comando transmitido", `${command}; aguardando ACK do firmware.`);
  } catch (error) {
    addLog("critical", "ESP32 CONTROL", error.message);
    showToast("Falha no comando", error.message);
  }
}

function injectSimulationScenario(scenario) {
  if (state.telemetryMode === "hardware") {
    showToast(
      "Ensaio bloqueado",
      "Cenarios artificiais nao podem substituir leituras do ESP32 conectado.",
    );
    return;
  }
  const labels = {
    drought: "Seca radicular",
    heat: "Carga termica",
    pressure: "Perda de pressao",
    nominal: "Condicao nominal",
  };
  if (scenario === "nominal") {
    state.habitat = core.createHabitatState({
      environmentId: state.environment,
      elapsedHours: state.habitat.elapsedHours,
    });
  } else {
    const deviations = {
      drought: { soilMoisture: 28 },
      heat: { temperature: 32, humidity: 73 },
      pressure: { pressure: 920 },
    };
    state.habitat = core.deriveTelemetry({
      ...state.habitat,
      ...deviations[scenario],
      timestamp: new Date().toISOString(),
    });
  }
  resetLunaControlState();
  updateTelemetry(true);
  updateSimulationUI({ charts: true, telemetry: false });
  refreshLunaRecommendation(true);
  addLog(
    scenario === "nominal" ? "success" : "warning",
    "DIGITAL TWIN TEST",
    `${labels[scenario]} injetada no modelo fisico.`,
  );
  showToast(
    labels[scenario],
    scenario === "nominal"
      ? "Setpoints do habitat foram restaurados."
      : "A Luna recalculou risco e intervencao.",
  );
}

function openProtocol() {
  const overlay = $("#protocolOverlay");
  overlay.classList.add("open");
  overlay.setAttribute("aria-hidden", "false");
  document.body.classList.add("protocol-open");
  (window.innerWidth <= 760 ? $("#protocolGlobalClose") : $("#closeProtocol")).focus();
  addLog("info", "SCIENCE PROGRAM", "Protocolo Regolith to Life aberto para revisao.");
}

function closeProtocol() {
  const overlay = $("#protocolOverlay");
  overlay.classList.remove("open");
  overlay.setAttribute("aria-hidden", "true");
  document.body.classList.remove("protocol-open");
}

function applyApollo17Protocol() {
  if (state.playing) toggleSimulation();
  resetLunaControlState();
  state.environment = "moon";
  state.cropId = "arabidopsis";
  state.substrateId = apollo17Protocol.substrate;
  state.day = 0;
  if (state.telemetryMode === "simulation") resetHabitatSimulation(0);
  state.solarMapOpen = false;
  elements.planetStage.classList.remove("solar-mode");
  $("#toggleSolarMap").textContent = "MAPA ORBITAL";
  renderEnvironment();
  renderCropCards("all");
  renderCropDetails();
  updateSimulationUI();
  closeProtocol();
  switchView("overview");
  addLog(
    "success",
    "SCIENCE PROGRAM",
    "Protocolo Apollo 17/70051 aplicado: Lua, Arabidopsis Col-0, janela de 0 a 20 dias.",
  );
  showToast("Protocolo aplicado", "Apollo 17/70051 e Arabidopsis Col-0 carregados no dia 0.");
}

function setSimulationSpeed(speed) {
  state.simulationSpeed = Number(speed);
  $$("[data-simulation-speed]").forEach((button) => {
    button.classList.toggle("active", Number(button.dataset.simulationSpeed) === state.simulationSpeed);
  });
  const secondsPerDay = 1 / (SIMULATION_DAYS_PER_SECOND * state.simulationSpeed);
  $("#simulationRateLabel").textContent =
    `1 dia simulado a cada ${formatNumber(secondsPerDay, 1)} s`;
}

function appendAiMessage(type, text) {
  const message = document.createElement("div");
  message.className = `ai-message ${type}`;
  message.innerHTML = `
    <span>${type === "user" ? "COMANDANTE" : "LUNA"}</span>
    <p>${escapeHtml(text)}</p>
    <small>AGORA</small>
  `;
  elements.aiMessages.append(message);
  elements.aiMessages.scrollTop = elements.aiMessages.scrollHeight;
}

function lunaResponse(intent) {
  const crop = currentCrop();
  const environment = currentEnvironment();
  const telemetry = state.telemetry;
  const harvestDays = Math.max(0, crop.cycle - state.day);
  const assessment = aiAssessment();
  const recommendation = state.lunaRecommendation || buildLunaRecommendation();
  const recommendationBefore = formatRecommendationValue(
    recommendation.metric,
    recommendation.before,
  );
  const recommendationTarget = formatRecommendationValue(
    recommendation.metric,
    recommendation.status === "applied"
      ? recommendation.actualAfter
      : recommendation.target,
  );
  const recommendationSummary =
    `${recommendation.title}: ${recommendationBefore} → ${recommendationTarget} ` +
    `(${recommendation.confidence}% de confianca).`;
  const reasonSummary = assessment.reasons.length
    ? assessment.reasons.join(", ")
    : "variaveis disponiveis dentro dos guardrails";
  const sourceLabel = telemetry.source === "ESP32"
    ? "telemetria ESP32 combinada ao contexto integrado"
    : telemetry.integratedRecordId
      ? "dataset integrado e modelo físico"
      : "modelo físico";

  const responses = {
    diagnosis:
      `Diagnostico baseado em ${sourceLabel}, com ${assessment.confidence}% de confianca operacional. ` +
      `${crop.name} apresenta ${formatNumber(telemetry.health)}% de saude e ` +
      `${nullableFormat(telemetry.soilMoisture, 1, "%")} de umidade radicular. ` +
      `Risco ${assessment.risk.toLowerCase()}; leitura principal: ${reasonSummary}. ` +
      `${telemetry.suitability.note} Acao priorizada: ${recommendationSummary}`,
    harvest:
      harvestDays === 0
        ? `${crop.name} atingiu a janela simulada de colheita. Confirme biomassa, umidade foliar e qualidade antes do corte.`
        : `Restam ${formatNumber(harvestDays, 1)} dias para ` +
          `${isApollo17Mode(crop) ? "o fim da janela modelada" : `a colheita de ${crop.name}`}. ` +
          `A confiança combinada do modelo é de ${assessment.confidence}%.`,
    lighting:
      `Para ${environment.name}, o PPFD atual e ${nullableFormat(telemetry.ppfd, 0, " umol/m2/s")} ` +
      `e a temperatura e ${nullableFormat(telemetry.temperature, 1, " °C")}. ${recommendationSummary} ` +
      "Lux convertido para PPFD permanece uma estimativa ate existir um sensor PAR.",
    irrigation:
      `Umidade radicular: ${nullableFormat(telemetry.soilMoisture, 1, "%")}; ` +
      `reservatorio: ${nullableFormat(telemetry.reservoir, 1, "%")}. ${recommendationSummary} ` +
      "A Luna usa pulsos limitados e exige nova leitura antes de repetir a intervencao.",
    reports:
      `Os dados ficam em Relatórios, no menu lateral. O histórico persiste no SpaceFarm Local Archive deste navegador. ` +
      `Ao exportar, os arquivos são enviados para a pasta Downloads do dispositivo.`,
    generic:
      `Analisei ${crop.name} em ${environment.name}. Risco ${assessment.risk.toLowerCase()}, ` +
      `${assessment.confidence}% de confiança e ${assessment.actions} ação preditiva prioritária. ` +
      `${recommendationSummary} Posso detalhar irrigação, iluminação, diagnóstico, colheita ou localizar os relatórios.`,
  };
  return responses[intent] || responses.generic;
}

function inferIntent(text) {
  const normalized = text.toLowerCase();
  if (normalized.includes("colheit")) return "harvest";
  if (normalized.includes("luz") || normalized.includes("ilumina")) return "lighting";
  if (normalized.includes("água") || normalized.includes("agua") || normalized.includes("irriga")) return "irrigation";
  if (normalized.includes("problema") || normalized.includes("diagn")) return "diagnosis";
  if (normalized.includes("relatorio") || normalized.includes("relatório") || normalized.includes("log") || normalized.includes("arquivo")) return "reports";
  return "generic";
}

function askLuna(text, intent = null) {
  appendAiMessage("user", text);
  setLunaMode("thinking");
  addLog("info", "LUNA AI", `Consulta recebida: ${text.slice(0, 120)}`);
  window.setTimeout(() => {
    const resolvedIntent = intent || inferIntent(text);
    setLunaMode("speaking");
    appendAiMessage("luna", lunaResponse(resolvedIntent));
    addLog("success", "LUNA AI", `Análise ${resolvedIntent} concluída.`);
    playTone(740, 0.08);
    window.setTimeout(() => setLunaMode("idle"), 1500);
  }, 760);
}

function createMissionReport() {
  const now = new Date();
  const crop = currentCrop();
  const environment = currentEnvironment();
  const stageNames = ["Germinacao", "Crescimento", "Desenvolvimento", "Colheita"];
  const apolloStageNames = ["Plantio / Imbibicao", "Germinacao", "Expansao foliar", "Roseta / estresse"];
  const assessment = aiAssessment();
  const suitability = state.telemetry.suitability;
  const telemetrySnapshot = Object.fromEntries([
    "timestamp",
    "source",
    "sourceQuality",
    "temperature",
    "humidity",
    "soilMoisture",
    "reservoir",
    "pressure",
    "lux",
    "ppfd",
    "co2Ppm",
    "oxygenPct",
    "radiationMsvDay",
    "externalRadiationMsvDay",
    "internalDoseMsvDay",
    "radiationTransmissionPct",
    "shieldingEfficiencyPct",
    "dustIndex",
    "dustImpactPct",
    "waterTransportIndex",
    "nutrientTransportIndex",
    "reducedConvectionIndex",
    "radiationMetabolismStressIndex",
    "growthActualMm",
    "growthPredictedMm",
    "growthVsPredictedPct",
    "growthStageIntegrated",
    "integratedRecordId",
    "integratedGroup",
    "ph",
    "ec",
    "vpd",
    "dli",
    "health",
    "growth",
    "baselineGrowth",
    "actuators",
    "sensorAvailability",
  ].map((key) => [key, state.telemetry[key]]));
  const report = {
    id: `SF-RPT-${now.toISOString().replace(/\D/g, "").slice(0, 14)}`,
    createdAt: now.toISOString(),
    environment: environment.name,
    region: environment.regions[state.regionIndex].name,
    crop: crop.name,
    day: Number(state.day.toFixed(3)),
    cycle: crop.cycle,
    stage: (isApollo17Mode(crop) ? apolloStageNames : stageNames)[stageForDay(state.day, crop.cycle, crop)],
    telemetry: telemetrySnapshot,
    confidence: assessment.confidence,
    analysis: lunaResponse("diagnosis"),
    provenance: {
      telemetrySource: state.telemetry.source,
      schemaVersion: state.telemetry.schemaVersion || core.SCHEMA_VERSION,
      coreVersion: core.VERSION,
      growthModel: apollo17Protocol.id,
      substrateSample: state.substrateId === "APOLLO_17" ? "70051" : state.substrateId,
      integratedDatasetSource: state.integratedDatasetSource,
      integratedRecordId: state.telemetry.integratedRecordId,
      integratedGroup: state.telemetry.integratedGroup,
    },
    biology: {
      environmentalFactor: state.biologicalFactor,
      suitability: suitability.suitability,
      modelClass: suitability.modelClass,
      confidence: suitability.confidence,
      missingVariables: suitability.missing,
      note: suitability.note,
    },
    lunaValidation: assessment.validation,
  };
  state.reports.unshift(report);
  state.reports = state.reports.slice(0, 60);
  persistArchive();
  renderReports();
  addLog("success", "REPORT ENGINE", `Relatorio ${report.id} consolidado e arquivado.`);
  return report;
}

function generateReport() {
  const overlay = $("#reportOverlay");
  const progress = $("#reportProgress");
  const status = $("#reportStatus");
  const detail = $("#reportDetail");
  overlay.classList.add("open");
  overlay.setAttribute("aria-hidden", "false");
  progress.style.width = "8%";
  status.textContent = "Compilando telemetria...";
  detail.textContent =
    `Consolidando ${state.logs.length} eventos e o pacote ambiental mais recente.`;

  const stages = [
    [33, "Validando séries ambientais...", "Conferindo consistência, lacunas e eventos críticos."],
    [67, "Executando análise Luna AI...", "Calculando tendências de produtividade e sustentabilidade."],
    [100, "Relatório concluído", "Mission Report SF-01 pronto para revisão do operador."],
  ];
  stages.forEach(([value, title, text], index) => {
    window.setTimeout(() => {
      progress.style.width = `${value}%`;
      status.textContent = title;
      detail.textContent = text;
      if (value === 100) {
        const report = createMissionReport();
        window.setTimeout(() => {
          overlay.classList.remove("open");
          overlay.setAttribute("aria-hidden", "true");
          showToast("Relatório arquivado", `${report.id} está disponível em Relatórios.`);
        }, 900);
      }
    }, (index + 1) * 750);
  });
}

function exportReportsJson() {
  if (!state.reports.length) {
    showToast("Arquivo vazio", "Gere um relatório antes de exportar.");
    return;
  }
  downloadBlob(
    `spacefarm-reports-${new Date().toISOString().slice(0, 10)}.json`,
    JSON.stringify(state.reports, null, 2),
    "application/json;charset=utf-8",
  );
  addLog("success", "DATA VAULT", "Arquivo JSON de relatorios exportado para Downloads.");
}

function csvCell(value) {
  return `"${String(value ?? "").replaceAll('"', '""')}"`;
}

function exportLogsCsv() {
  if (!state.logs.length) {
    showToast("Arquivo vazio", "Não há eventos para exportar.");
    return;
  }
  const header = ["timestamp", "nivel", "origem", "mensagem", "ambiente", "cultivo", "dia"];
  const rows = state.logs.map((entry) => [
    entry.createdAt,
    entry.level,
    entry.source,
    entry.message,
    entry.environment,
    entry.crop,
    entry.day,
  ]);
  const csv = [header, ...rows].map((row) => row.map(csvCell).join(",")).join("\r\n");
  downloadBlob(
    `spacefarm-logs-${new Date().toISOString().slice(0, 10)}.csv`,
    `\uFEFF${csv}`,
    "text/csv;charset=utf-8",
  );
  addLog("success", "DATA VAULT", "Log operacional CSV exportado para Downloads.");
}

function clearLogs() {
  if (!window.confirm("Limpar todo o log operacional armazenado neste navegador?")) return;
  state.logs = [];
  persistArchive();
  addLog("warning", "DATA VAULT", "Historico anterior removido pelo operador.");
  showToast("Log reiniciado", "O audit trail anterior foi removido do armazenamento local.");
}

function setupStarfield() {
  const canvas = $("#starfield");
  const context = canvas.getContext("2d");
  const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let stars = [];
  let animationFrame = null;

  function resize() {
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = window.innerWidth * ratio;
    canvas.height = window.innerHeight * ratio;
    canvas.style.width = `${window.innerWidth}px`;
    canvas.style.height = `${window.innerHeight}px`;
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    stars = Array.from({ length: Math.floor(window.innerWidth / 7) }, () => ({
      x: Math.random() * window.innerWidth,
      y: Math.random() * window.innerHeight,
      radius: Math.random() * 1.25 + 0.18,
      alpha: Math.random() * 0.66 + 0.12,
      speed: Math.random() * 0.035 + 0.006,
    }));
  }

  function draw() {
    context.clearRect(0, 0, window.innerWidth, window.innerHeight);
    stars.forEach((star) => {
      star.y += reducedMotion ? 0 : star.speed;
      if (star.y > window.innerHeight) star.y = 0;
      context.beginPath();
      context.arc(star.x, star.y, star.radius, 0, Math.PI * 2);
      context.fillStyle = `rgba(185, 224, 255, ${star.alpha})`;
      context.fill();
    });
    if (!reducedMotion) animationFrame = window.requestAnimationFrame(draw);
  }

  resize();
  draw();
  window.addEventListener("resize", () => {
    if (animationFrame) window.cancelAnimationFrame(animationFrame);
    resize();
    draw();
  });
}

function setupDigitalTwins() {
  try {
    if (!window.SpaceFarm3D) throw new Error("SpaceFarm3D module unavailable.");
    state.planetRenderer = new window.SpaceFarm3D.PlanetRenderer(elements.planetCanvas, {
      moonTexture: "assets/moon_8k_color_hq.jpg",
      marsTexture: "assets/mars_8k_color_hq.jpg",
      onReady: () => $("#planetLoading").classList.add("hidden"),
    });
    state.plantRenderer = new window.SpaceFarm3D.PlantRenderer($("#plant3dCanvas"));
    state.planetRenderer.setEnvironment(state.environment);
    state.planetRenderer.setView(state.rotationX, state.rotationY, state.zoom);
    addLog("success", "3D ENGINE", "Gemeos digitais WebGL inicializados com iluminacao volumetrica.");
    window.setTimeout(() => $("#planetLoading").classList.add("hidden"), 1800);
  } catch (error) {
    console.error("SpaceFarm WebGL initialization failed.", error);
    $("#planetLoading").innerHTML = "WEBGL INDISPONIVEL<br>USANDO PAINEL DE DADOS";
    addLog("critical", "3D ENGINE", `Falha ao iniciar WebGL: ${error.message}`);
  }
}

function setupEvents() {
  $$(".nav-item[data-view], .top-nav-item[data-view]").forEach((button) => {
    button.addEventListener("click", () => switchView(button.dataset.view));
  });

  $$(".environment-chip").forEach((button) => {
    button.addEventListener("click", () => {
      selectEnvironment(button.dataset.environment);
    });
  });

  $$(".solar-node").forEach((button) => {
    button.addEventListener("click", () => selectEnvironment(button.dataset.environment));
  });

  $$(".filter-chip").forEach((button) => {
    button.addEventListener("click", () => {
      $$(".filter-chip").forEach((item) => item.classList.remove("active"));
      button.classList.add("active");
      renderCropCards(button.dataset.filter);
    });
  });

  $("#zoomIn").addEventListener("click", () => setZoom(state.zoom + 0.1));
  $("#zoomOut").addEventListener("click", () => setZoom(state.zoom - 0.1));
  $("#resetPlanet").addEventListener("click", () => {
    state.rotationX = -8;
    state.rotationY = -12;
    setZoom(1);
  });
  $("#toggleSolarMap").addEventListener("click", () => {
    state.solarMapOpen = !state.solarMapOpen;
    elements.planetStage.classList.toggle("solar-mode", state.solarMapOpen);
    $("#toggleSolarMap").textContent = state.solarMapOpen ? "VOLTAR AO GLOBO" : "MAPA ORBITAL";
    playTone(470);
  });

  elements.dayRange.addEventListener("input", (event) => {
    state.playLastTimestamp = 0;
    setSimulationDay(Number(event.target.value));
  });
  $("#prevDay").addEventListener("click", () => setSimulationDay(state.day - 1));
  $("#nextDay").addEventListener("click", () => setSimulationDay(state.day + 1));
  $("#playSimulation").addEventListener("click", toggleSimulation);
  $$("[data-simulation-speed]").forEach((button) => {
    button.addEventListener("click", () => setSimulationSpeed(button.dataset.simulationSpeed));
  });

  $("#openSeedFromHero").addEventListener("click", () => switchView("cultivation"));
  $("#startMissionButton").addEventListener("click", () => {
    resetLunaControlState();
    state.day = 0;
    if (state.telemetryMode === "simulation") resetHabitatSimulation(0);
    updateSimulationUI();
    switchView("overview");
    addLog("success", "MISSION CORE", `Novo ciclo iniciado com ${currentCrop().name}.`);
    showToast("Novo ciclo iniciado", `${currentCrop().name} foi atribuído à Box SF-01.`);
  });
  $("#applyCropButton").addEventListener("click", () => {
    resetLunaControlState();
    state.day = 0;
    if (state.telemetryMode === "simulation") resetHabitatSimulation(0);
    updateSimulationUI();
    switchView("overview");
    addLog(
      "success",
      "SEED VAULT",
      `${currentCrop().name} aplicado a SpaceFarm Box em ${currentEnvironment().name}.`,
    );
    showToast("Carga biológica aplicada", `${currentCrop().name} configurado para ${currentEnvironment().name}.`);
  });

  $("#lunaAiButton").addEventListener("click", openAi);
  $("#openAiRail").addEventListener("click", openAi);
  $("#openAiFromAlert").addEventListener("click", openAi);
  $("#closeAi").addEventListener("click", closeAi);
  $("#openProtocol").addEventListener("click", openProtocol);
  $("#closeProtocol").addEventListener("click", closeProtocol);
  $("#closeProtocolMobile").addEventListener("click", closeProtocol);
  $("#protocolGlobalClose").addEventListener("click", closeProtocol);
  $("#applyProtocol").addEventListener("click", applyApollo17Protocol);
  $("#applyAiRecommendation").addEventListener("click", applyLunaRecommendation);
  $("#connectEsp32").addEventListener("click", connectEsp32);
  $("#connectEsp32Control").addEventListener("click", connectEsp32);
  $("#disconnectEsp32").addEventListener("click", disconnectEsp32);
  $$("[data-esp-command]").forEach((button) => {
    button.addEventListener("click", () => sendEspCommand(button.dataset.espCommand));
  });
  $$("[data-simulation-scenario]").forEach((button) => {
    button.addEventListener("click", () => {
      injectSimulationScenario(button.dataset.simulationScenario);
      openAi();
    });
  });

  $$(".quick-prompts button").forEach((button) => {
    button.addEventListener("click", () => {
      const labels = {
        diagnosis: "Faça um diagnóstico completo do cultivo.",
        harvest: "Qual é a previsão de colheita?",
        lighting: "Como otimizar a iluminação?",
        reports: "Onde encontro os relatórios e logs da missão?",
      };
      askLuna(labels[button.dataset.prompt], button.dataset.prompt);
    });
  });

  $("#aiForm").addEventListener("submit", (event) => {
    event.preventDefault();
    const input = $("#aiInput");
    const text = input.value.trim();
    if (!text) return;
    input.value = "";
    askLuna(text);
  });

  $("#soundToggle").addEventListener("click", () => {
    state.sound = !state.sound;
    $(".sound-icon").classList.toggle("muted", !state.sound);
    if (state.sound) playTone(660, 0.12);
    showToast("Feedback sonoro", state.sound ? "Sons de interface ativados." : "Sons de interface desativados.");
  });

  $$(".chart-tabs button").forEach((button) => {
    button.addEventListener("click", () => {
      $$(".chart-tabs button").forEach((item) => item.classList.remove("active"));
      button.classList.add("active");
      state.chartMetric = button.dataset.chartMetric;
      drawMissionChart();
    });
  });

  $("#generateReport").addEventListener("click", generateReport);
  $("#generateReportVault").addEventListener("click", generateReport);
  $("#exportReportsJson").addEventListener("click", exportReportsJson);
  $("#exportLogsCsv").addEventListener("click", exportLogsCsv);
  $("#clearLogs").addEventListener("click", clearLogs);
  $("#logLevelFilter").addEventListener("change", renderLogs);
  $("#logSearch").addEventListener("input", renderLogs);

  $$(".feed-item").forEach((button) => {
    button.addEventListener("click", () => {
      const action = $("strong", button).textContent;
      addLog("info", "MISSION CONTROL", `${action} registrado pelo operador.`);
      showToast("Ação registrada", `${action} adicionado ao log da missão.`);
    });
  });

  $("#reportOverlay").addEventListener("click", (event) => {
    if (event.target === event.currentTarget) {
      event.currentTarget.classList.remove("open");
    }
  });

  $("#protocolOverlay").addEventListener("click", (event) => {
    if (event.target === event.currentTarget) closeProtocol();
  });

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      closeAi();
      closeProtocol();
    }
  });

  window.addEventListener("resize", () => {
    window.requestAnimationFrame(() => {
      drawGrowthChart();
      drawSuccessChart();
      drawMissionChart();
    });
  });
}

async function initialize() {
  setupStarfield();
  loadArchive();
  await loadIntegratedDataset();
  resetHabitatSimulation(state.day);
  setupDigitalTwins();
  setupPlanetInteraction();
  setupEvents();
  updateEspConnectionUi();
  setupLunaWaveform();
  renderEnvironment();
  renderCropCards();
  renderCropDetails();
  setSimulationSpeed(state.simulationSpeed);
  updateSimulationUI();
  updateTelemetry(true);
  renderMissionClock();
  const urlParameters = new URLSearchParams(window.location.search);
  const requestedView = urlParameters.get("view");
  if (["overview", "cultivation", "environments", "control", "reports"].includes(requestedView)) {
    switchView(requestedView);
  }
  if (urlParameters.get("ai") === "open") {
    window.setTimeout(openAi, 180);
  }
  if (urlParameters.get("protocol") === "open") {
    window.setTimeout(openProtocol, 180);
  }
  if (["1", "4", "12"].includes(urlParameters.get("speed"))) {
    setSimulationSpeed(Number(urlParameters.get("speed")));
  }
  if (urlParameters.get("autoplay") === "true") {
    window.setTimeout(toggleSimulation, 220);
  }

  window.setInterval(() => {
    state.missionSeconds += 1;
    renderMissionClock();
  }, 1000);

  window.setInterval(() => updateTelemetry(), 1800);

  window.setTimeout(() => {
    drawGrowthChart();
    drawSuccessChart();
    drawMissionChart();
  }, 120);

  addLog(
    state.integratedDataset.length ? "success" : "critical",
    "INTEGRATED DATASET",
    state.integratedDataset.length
      ? `${state.integratedDataset.length} registros carregados de ${state.integratedDatasetSource}.`
      : `Falha ao carregar o dataset integrado: ${state.integratedDatasetError?.message || "erro desconhecido"}.`,
  );
}

initialize().catch((error) => {
  console.error("SpaceFarm initialization failed.", error);
  setText("#datasetLoadStatus", `FALHA NA INICIALIZAÇÃO / ${error.message}`);
});
