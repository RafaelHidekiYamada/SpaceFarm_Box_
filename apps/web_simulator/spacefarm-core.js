(function attachSpaceFarmCore(globalScope) {
  "use strict";

  const VERSION = "3.0.0";
  const SCHEMA_VERSION = "spacefarm.telemetry.v3";

  const clamp = (value, minimum, maximum) =>
    Math.max(minimum, Math.min(maximum, value));

  const GUARDRAILS = {
    temperature: {
      label: "Temperatura do ar",
      unit: "°C",
      target: 23,
      normal: [18, 28],
      critical: [15, 34],
      source: "SpaceFarm Box / faixa interna do habitat",
    },
    humidity: {
      label: "Umidade relativa",
      unit: "%",
      target: 60,
      normal: [40, 70],
      critical: [30, 80],
      source: "SpaceFarm Box / faixa interna do habitat",
    },
    soilMoisture: {
      label: "Umidade do substrato",
      unit: "%",
      target: 56,
      normal: [40, 70],
      critical: [25, 85],
      source: "SpaceFarm Box / firmware ESP32",
    },
    pressure: {
      label: "Pressão interna",
      unit: "hPa",
      target: 1013.25,
      normal: [950, 1050],
      critical: [900, 1100],
      source: "SpaceFarm Box / habitat pressurizado",
    },
    co2Ppm: {
      label: "CO₂",
      unit: "ppm",
      target: 1000,
      normal: [600, 1500],
      critical: [350, 5000],
      source: "Faixa operacional conservadora dentro da capacidade NASA APH",
    },
    ppfd: {
      label: "PPFD",
      unit: "µmol m⁻² s⁻¹",
      target: 180,
      normal: [120, 260],
      critical: [40, 600],
      source: "Setpoint de pesquisa para Arabidopsis / LED",
    },
    ph: {
      label: "pH da solução",
      unit: "pH",
      target: 5.7,
      normal: [5.5, 6.2],
      critical: [4.8, 7],
      source: "Protocolo Apollo: solução MS 0,125x em pH 5,7",
    },
    ec: {
      label: "Condutividade elétrica",
      unit: "mS/cm",
      target: 1.2,
      normal: [0.8, 1.6],
      critical: [0.4, 2.4],
      source: "Setpoint experimental da solução nutritiva",
    },
    vpd: {
      label: "Déficit de pressão de vapor",
      unit: "kPa",
      target: 0.9,
      normal: [0.55, 1.25],
      critical: [0.2, 2],
      source: "Derivado de temperatura e umidade",
    },
    radiationMsvDay: {
      label: "Dose no habitat",
      unit: "mSv/d",
      target: 0.05,
      normal: [0, 0.2],
      critical: [0, 0.8],
      source: "Referência de engenharia; requer dosímetro para validação",
    },
    externalRadiationMsvDay: {
      label: "Radiação externa",
      unit: "mSv/d",
      target: 0.9,
      normal: [0, 1.3],
      critical: [0, 2],
      source: "NASA RadLab / Artemis I e modelagem explícita do dataset integrado",
    },
    internalDoseMsvDay: {
      label: "Dose interna estimada",
      unit: "mSv/d",
      target: 0.2,
      normal: [0, 0.5],
      critical: [0, 0.8],
      source: "Dose modelada a partir da radiação externa e transmissão da blindagem",
    },
    radiationTransmissionPct: {
      label: "Transmissão de radiação",
      unit: "%",
      target: 20,
      normal: [0, 40],
      critical: [0, 60],
      source: "Proxy de blindagem baseado em NASA RadLab / Artemis I",
    },
    oxygenPct: {
      label: "Oxigênio interno",
      unit: "%",
      target: 20.9,
      normal: [20, 23],
      critical: [18, 24],
      source: "Faixa operacional de atmosfera fechada / ECLSS",
    },
    dustIndex: {
      label: "Índice de poeira lunar",
      unit: "índice",
      target: 0.2,
      normal: [0, 0.45],
      critical: [0, 0.7],
      source: "NASA lunar regolith hazards com atividade modelada no dataset",
    },
    waterTransportIndex: {
      label: "Transporte de água",
      unit: "índice",
      target: 1,
      normal: [0.76, 1.1],
      critical: [0.65, 1.2],
      source: "Modelagem explícita de transporte em gravidade parcial",
    },
    nutrientTransportIndex: {
      label: "Transporte de nutrientes",
      unit: "índice",
      target: 1,
      normal: [0.79, 1.1],
      critical: [0.65, 1.2],
      source: "Modelagem explícita de transporte em gravidade parcial",
    },
    growthVsPredictedPct: {
      label: "Crescimento real versus previsto",
      unit: "%",
      target: 100,
      normal: [80, 115],
      critical: [65, 130],
      source: "Comparação entre a curva integrada e a referência terrestre",
    },
  };

  const RISK_METRICS = [
    "temperature",
    "humidity",
    "soilMoisture",
    "pressure",
    "co2Ppm",
    "oxygenPct",
    "ppfd",
    "ph",
    "ec",
    "vpd",
    "externalRadiationMsvDay",
    "internalDoseMsvDay",
    "radiationTransmissionPct",
    "dustIndex",
    "waterTransportIndex",
    "nutrientTransportIndex",
    "growthVsPredictedPct",
  ];

  const ENVIRONMENTS = {
    moon: {
      gravityG: 0.165,
      externalPressureHpa: 0.000000003,
      dayTemperatureC: 127,
      nightTemperatureC: -173,
      cycleHours: 708.7,
      radiationMsvDay: 0.9,
      shieldingTransmission: 0.08,
      evidence: "NASA lunar reference / habitat model",
    },
    mars: {
      gravityG: 0.379,
      externalPressureHpa: 6.1,
      dayTemperatureC: 20,
      nightTemperatureC: -125,
      cycleHours: 24.66,
      radiationMsvDay: 0.67,
      shieldingTransmission: 0.1,
      evidence: "Conceptual environment profile",
    },
    iss: {
      gravityG: 0.000001,
      externalPressureHpa: 0,
      dayTemperatureC: -100,
      nightTemperatureC: -100,
      cycleHours: 1.55,
      radiationMsvDay: 0.5,
      shieldingTransmission: 0.25,
      evidence: "Conceptual ISS profile",
    },
    europa: {
      gravityG: 0.134,
      externalPressureHpa: 0.000001,
      dayTemperatureC: -148,
      nightTemperatureC: -223,
      cycleHours: 85.2,
      radiationMsvDay: 5400,
      shieldingTransmission: 0.00001,
      evidence: "Conceptual high-radiation profile",
    },
    gateway: {
      gravityG: 0.000001,
      externalPressureHpa: 0,
      dayTemperatureC: -100,
      nightTemperatureC: -100,
      cycleHours: 157.4,
      radiationMsvDay: 1.1,
      shieldingTransmission: 0.12,
      evidence: "Conceptual cislunar profile",
    },
  };

  function saturationVaporPressureKpa(temperatureC) {
    return 0.6108 * Math.exp((17.27 * temperatureC) / (temperatureC + 237.3));
  }

  function calculateVpd(temperatureC, relativeHumidity) {
    return saturationVaporPressureKpa(temperatureC) *
      (1 - clamp(relativeHumidity, 0, 100) / 100);
  }

  function calculateDli(ppfd, photoperiodHours = 16) {
    return Math.max(0, ppfd) * clamp(photoperiodHours, 0, 24) * 3600 / 1000000;
  }

  function luxToPpfd(lux) {
    if (!Number.isFinite(Number(lux))) return null;
    return Math.max(0, Number(lux) * 0.015);
  }

  function externalTemperature(environmentId, elapsedHours = 0) {
    const environment = ENVIRONMENTS[environmentId] || ENVIRONMENTS.moon;
    const phase = (elapsedHours % environment.cycleHours) / environment.cycleHours;
    const illumination = (Math.sin(phase * Math.PI * 2 - Math.PI / 2) + 1) / 2;
    return environment.nightTemperatureC +
      (environment.dayTemperatureC - environment.nightTemperatureC) * illumination;
  }

  function createHabitatState(options = {}) {
    const environmentId = options.environmentId || "moon";
    const environment = ENVIRONMENTS[environmentId] || ENVIRONMENTS.moon;
    const state = {
      schemaVersion: SCHEMA_VERSION,
      source: "PHYSICS_ENGINE",
      sourceQuality: "estimated",
      timestamp: new Date().toISOString(),
      elapsedHours: Number(options.elapsedHours || 0),
      gravityG: Number(options.gravityG ?? environment.gravityG),
      externalPressurePa: Number(
        options.externalPressurePa ?? environment.externalPressureHpa * 100
      ),
      externalTemperatureC: Number(
        options.externalTemperatureC ??
          externalTemperature(environmentId, Number(options.elapsedHours || 0))
      ),
      externalTemperatureMinC: Number(
        options.externalTemperatureMinC ?? environment.nightTemperatureC
      ),
      externalTemperatureMaxC: Number(
        options.externalTemperatureMaxC ?? environment.dayTemperatureC
      ),
      thermalCyclePhase: options.thermalCyclePhase || "ciclo_modelado",
      temperature: Number(options.temperature ?? 23),
      humidity: Number(options.humidity ?? 60),
      soilMoisture: Number(options.soilMoisture ?? 56),
      reservoir: Number(options.reservoir ?? 72),
      pressure: Number(options.pressure ?? 1013.25),
      lux: Number(options.lux ?? 12000),
      ppfd: Number(options.ppfd ?? 180),
      co2Ppm: Number(options.co2Ppm ?? 1000),
      oxygenPct: Number(options.oxygenPct ?? 20.9),
      radiationMsvDay: Number(
        options.radiationMsvDay ??
          environment.radiationMsvDay * environment.shieldingTransmission
      ),
      externalRadiationMsvDay: Number(
        options.externalRadiationMsvDay ?? environment.radiationMsvDay
      ),
      internalDoseMsvDay: Number(
        options.internalDoseMsvDay ??
          environment.radiationMsvDay * environment.shieldingTransmission
      ),
      radiationTransmissionPct: Number(
        options.radiationTransmissionPct ?? environment.shieldingTransmission * 100
      ),
      shieldingEfficiencyPct: Number(
        options.shieldingEfficiencyPct ?? (1 - environment.shieldingTransmission) * 100
      ),
      dustIndex: Number(options.dustIndex ?? (environmentId === "moon" ? 0.28 : 0)),
      dustImpactPct: Number(options.dustImpactPct ?? (environmentId === "moon" ? 1.8 : 0)),
      waterTransportIndex: Number(options.waterTransportIndex ?? 0.92),
      nutrientTransportIndex: Number(options.nutrientTransportIndex ?? 0.92),
      reducedConvectionIndex: Number(
        options.reducedConvectionIndex ?? (environmentId === "moon" ? 0.35 : 1)
      ),
      radiationMetabolismStressIndex: Number(
        options.radiationMetabolismStressIndex ?? 0.08
      ),
      growthActualMm: options.growthActualMm ?? null,
      growthPredictedMm: options.growthPredictedMm ?? null,
      growthVsPredictedPct: Number(options.growthVsPredictedPct ?? 100),
      closedAtmosphereStatus: options.closedAtmosphereStatus || "FECHADA / CONTROLADA",
      habitatControlStatus: options.habitatControlStatus || "CORE FÍSICO",
      ph: Number(options.ph ?? 5.7),
      ec: Number(options.ec ?? 1.2),
      airFlow: Number(options.airFlow ?? 0.45),
      waterRecoveredPct: Number(options.waterRecoveredPct ?? 82),
      actuators: {
        automatic: options.actuators?.automatic ?? true,
        pump: options.actuators?.pump ?? false,
        fan: options.actuators?.fan ?? false,
        light: options.actuators?.light ?? true,
        pressureRegulator: options.actuators?.pressureRegulator ?? true,
        co2Injector: options.actuators?.co2Injector ?? true,
      },
      sensorAvailability: {
        temperature: true,
        humidity: true,
        soilMoisture: true,
        pressure: true,
        lux: true,
        ppfd: false,
        co2Ppm: false,
        radiationMsvDay: false,
        ph: false,
        ec: false,
        ...options.sensorAvailability,
      },
    };
    return deriveTelemetry(state, options.photoperiodHours);
  }

  function automaticActuators(state, missionHour, photoperiodHours) {
    const actuators = { ...state.actuators };
    if (!actuators.automatic) return actuators;

    if (state.soilMoisture < 42) actuators.pump = true;
    if (state.soilMoisture > 58) actuators.pump = false;
    if (state.temperature > 27 || state.humidity > 68) actuators.fan = true;
    if (state.temperature < 25 && state.humidity < 63) actuators.fan = false;
    actuators.light = missionHour < photoperiodHours;
    actuators.pressureRegulator = state.pressure < 1008;
    actuators.co2Injector = state.co2Ppm < 850;
    return actuators;
  }

  function deriveTelemetry(state, photoperiodHours = 16) {
    const telemetry = { ...state };
    telemetry.vpd = calculateVpd(telemetry.temperature, telemetry.humidity);
    telemetry.dli = calculateDli(telemetry.ppfd, photoperiodHours);
    telemetry.timestamp = telemetry.timestamp || new Date().toISOString();
    return telemetry;
  }

  function stepHabitat(previous, options = {}) {
    const environmentId = options.environmentId || "moon";
    const environment = ENVIRONMENTS[environmentId] || ENVIRONMENTS.moon;
    const dtHours = clamp(Number(options.dtHours || 0), 0, 24);
    const photoperiodHours = clamp(Number(options.photoperiodHours ?? 16), 0, 24);
    const next = {
      ...previous,
      actuators: { ...previous.actuators, ...options.actuators },
      sensorAvailability: { ...previous.sensorAvailability },
    };
    next.elapsedHours = Number(previous.elapsedHours || 0) + dtHours;
    const missionHour = ((next.elapsedHours % 24) + 24) % 24;
    next.actuators = automaticActuators(next, missionHour, photoperiodHours);

    const outside = externalTemperature(environmentId, next.elapsedHours);
    next.gravityG = environment.gravityG;
    next.externalPressurePa = environment.externalPressureHpa * 100;
    next.externalTemperatureC = outside;
    next.externalTemperatureMinC = environment.nightTemperatureC;
    next.externalTemperatureMaxC = environment.dayTemperatureC;
    next.thermalCyclePhase = "ciclo_modelado";
    const passiveLeak = (outside - next.temperature) * 0.000035 * dtHours;
    const ledHeat = next.actuators.light ? 0.085 * dtHours : 0;
    const fanCooling = next.actuators.fan ? (23 - next.temperature) * 0.19 * dtHours : 0;
    const thermalControl = (23 - next.temperature) * 0.08 * dtHours;
    next.temperature = clamp(
      next.temperature + passiveLeak + ledHeat + fanCooling + thermalControl,
      10,
      38,
    );

    const transpiration = (next.actuators.light ? 0.23 : 0.07) * dtHours;
    const pumpWater = next.actuators.pump && next.reservoir > 0 ? 4.2 * dtHours : 0;
    next.soilMoisture = clamp(
      next.soilMoisture - transpiration + pumpWater,
      0,
      100,
    );
    next.reservoir = clamp(
      next.reservoir - pumpWater * 0.38 + transpiration * 0.22,
      0,
      100,
    );

    const humidityFromPlant = (next.actuators.light ? 0.16 : 0.05) * dtHours;
    const humidityFromPump = next.actuators.pump ? 0.28 * dtHours : 0;
    const dehumidification = next.actuators.fan ? (next.humidity - 58) * 0.22 * dtHours : 0;
    next.humidity = clamp(
      next.humidity + humidityFromPlant + humidityFromPump - dehumidification,
      20,
      95,
    );

    next.ppfd = next.actuators.light ? GUARDRAILS.ppfd.target : 0;
    next.lux = next.ppfd / 0.015;
    const photosynthesis = next.actuators.light
      ? clamp(next.ppfd / GUARDRAILS.ppfd.target, 0, 1.4) * 11 * dtHours
      : 0;
    const respiration = next.actuators.light ? 2.2 * dtHours : 5.2 * dtHours;
    const injection = next.actuators.co2Injector ? 18 * dtHours : 0;
    next.co2Ppm = clamp(
      next.co2Ppm - photosynthesis + respiration + injection,
      250,
      5000,
    );
    next.oxygenPct = clamp(
      next.oxygenPct + photosynthesis * 0.000035 - respiration * 0.000018,
      19.5,
      23.5,
    );

    const leakLoss = Math.max(0, next.pressure - environment.externalPressureHpa) *
      0.0000025 * dtHours;
    const pressureRecovery = next.actuators.pressureRegulator
      ? (GUARDRAILS.pressure.target - next.pressure) * 0.32 * dtHours
      : 0;
    next.pressure = clamp(next.pressure - leakLoss + pressureRecovery, 850, 1060);

    next.radiationMsvDay =
      environment.radiationMsvDay * environment.shieldingTransmission;
    next.externalRadiationMsvDay = environment.radiationMsvDay;
    next.internalDoseMsvDay = next.radiationMsvDay;
    next.radiationTransmissionPct = environment.shieldingTransmission * 100;
    next.shieldingEfficiencyPct = (1 - environment.shieldingTransmission) * 100;
    next.airFlow = next.actuators.fan ? 0.8 : 0.35;
    next.waterRecoveredPct = clamp(
      82 + (next.actuators.fan ? 3 : 0) - Math.max(0, 45 - next.soilMoisture) * 0.2,
      55,
      96,
    );
    next.timestamp = new Date().toISOString();
    next.source = "PHYSICS_ENGINE";
    next.sourceQuality = "estimated";
    return deriveTelemetry(next, photoperiodHours);
  }

  function normalizeEspTelemetry(payload, fallback = {}) {
    if (!payload || typeof payload !== "object") {
      throw new TypeError("Telemetria ESP32 inválida.");
    }
    const numberOrNull = (value) => {
      const number = Number(value);
      return Number.isFinite(number) ? number : null;
    };
    const lux = numberOrNull(payload.luminosidade_lux);
    const ppfd = luxToPpfd(lux);
    const temperature = numberOrNull(payload.temperatura);
    const humidity = numberOrNull(payload.umidade_ar);
    const measuredPressure =
      payload.sensores?.pressao_origem !== "SIMULADA"
        ? numberOrNull(payload.pressao)
        : null;
    const telemetry = {
      schemaVersion: payload.schema_version || SCHEMA_VERSION,
      source: "ESP32",
      sourceQuality: "mixed",
      timestamp: new Date().toISOString(),
      uptimeMs: numberOrNull(payload.uptime_ms),
      environmentId: String(payload.corpo_celeste || "LUA").toLowerCase(),
      substrateId: payload.substrato || fallback.substrateId || "APOLLO_17",
      day: numberOrNull(payload.dia_cultivo),
      temperature,
      humidity,
      soilMoisture: numberOrNull(payload.umidade_solo),
      reservoir: numberOrNull(fallback.reservoir) ?? 72,
      pressure: measuredPressure,
      pressureFallback: numberOrNull(payload.pressao),
      lux,
      ppfd,
      co2Ppm: null,
      oxygenPct: null,
      radiationMsvDay: null,
      ph: null,
      ec: null,
      airFlow: payload.atuadores?.ventilador ? 0.8 : 0.35,
      waterRecoveredPct: null,
      riskReported: payload.risco_operacional || payload.risco || null,
      actuators: {
        automatic: Boolean(payload.controle_automatico),
        pump: Boolean(payload.atuadores?.bomba),
        fan: Boolean(payload.atuadores?.ventilador),
        light: Boolean(payload.atuadores?.luz_cultivo),
        pressureRegulator: false,
        co2Injector: false,
      },
      sensorAvailability: {
        temperature: temperature !== null,
        humidity: humidity !== null,
        soilMoisture: numberOrNull(payload.umidade_solo) !== null,
        pressure: measuredPressure !== null,
        lux: lux !== null,
        ppfd: false,
        co2Ppm: Boolean(payload.sensores?.co2_disponivel),
        radiationMsvDay: Boolean(payload.sensores?.radiacao_disponivel),
        ph: false,
        ec: false,
      },
      sensorHealth: payload.sensores || {},
      raw: payload,
    };
    telemetry.vpd = temperature !== null && humidity !== null
      ? calculateVpd(temperature, humidity)
      : null;
    telemetry.dli = ppfd === null ? null : calculateDli(ppfd, 16);
    return telemetry;
  }

  function variableStatus(metric, value) {
    const guardrail = GUARDRAILS[metric];
    if (!guardrail || value === null || !Number.isFinite(Number(value))) {
      return { level: "UNAVAILABLE", score: 0, guardrail };
    }
    const numeric = Number(value);
    if (numeric < guardrail.critical[0] || numeric > guardrail.critical[1]) {
      return { level: "CRITICAL", score: 2, guardrail };
    }
    if (numeric < guardrail.normal[0] || numeric > guardrail.normal[1]) {
      return { level: "ATTENTION", score: 1, guardrail };
    }
    return { level: "NORMAL", score: 0, guardrail };
  }

  function agronomicSuitability(telemetry, context = {}) {
    const factors = {};
    const missing = [];
    const bell = (value, target, width) =>
      Math.exp(-0.5 * Math.pow((value - target) / width, 2));
    const use = (metric, calculator) => {
      const value = telemetry[metric];
      if (value === null || !Number.isFinite(Number(value))) {
        missing.push(metric);
        return;
      }
      factors[metric] = clamp(calculator(Number(value)), 0.05, 1);
    };

    use("temperature", (value) => bell(value, 23, 5.2));
    use("vpd", (value) => bell(value, 0.9, 0.52));
    use("soilMoisture", (value) => bell(value, 56, 18));
    use("ppfd", (value) => bell(value, 180, 125));
    use("co2Ppm", (value) => bell(value, 1000, 1000));
    use("pressure", (value) => bell(value, 1013.25, 90));
    use("ph", (value) => bell(value, 5.7, 0.65));
    use("ec", (value) => bell(value, 1.2, 0.7));
    use("radiationMsvDay", (value) => Math.exp(-Math.max(0, value - 0.1) * 0.7));

    const values = Object.values(factors);
    const suitability = values.length
      ? Math.pow(values.reduce((product, value) => product * value, 1), 1 / values.length)
      : 0.5;
    const environmentId = context.environmentId || "moon";
    const validatedDomain =
      environmentId === "moon" &&
      context.cropId === "arabidopsis" &&
      context.substrateId === "APOLLO_17" &&
      Number(context.day) >= 0 &&
      Number(context.day) <= 20;
    const uncertaintyMultiplier =
      1 + missing.length * 0.12 + (validatedDomain ? 0 : 0.85);
    return {
      suitability,
      growthMultiplier: clamp(0.55 + suitability * 0.45, 0.35, 1),
      factors,
      missing,
      validatedDomain,
      modelClass: validatedDomain
        ? "EXPERIMENTAL_BASELINE_WITH_PHYSICS_SCENARIO"
        : "CONCEPTUAL_EXTRAPOLATION",
      uncertaintyMultiplier,
      confidence: Math.round(clamp(
        (validatedDomain ? 68.75 : 35) - missing.length * 4 - (1 - suitability) * 22,
        12,
        68.75,
      )),
      note: validatedDomain
        ? "A curva Apollo é experimental; os efeitos ambientais são cenários mecanísticos ainda não validados em voo."
        : "Não existem dados experimentais do projeto para validar esta combinação.",
    };
  }

  function assessTelemetry(telemetry, context = {}) {
    const statuses = Object.fromEntries(
      RISK_METRICS.map((metric) => [metric, variableStatus(metric, telemetry[metric])]),
    );
    const available = Object.values(statuses).filter((status) => status.level !== "UNAVAILABLE");
    const critical = available.filter((status) => status.level === "CRITICAL").length;
    const attention = available.filter((status) => status.level === "ATTENTION").length;
    const risk = critical > 0 || attention >= 2
      ? "CRITICO"
      : attention === 1
        ? "ATENCAO"
        : "NORMAL";
    const sourcePenalty = telemetry.source === "ESP32" ? 0 : 10;
    const availabilityRatio = available.length / RISK_METRICS.length;
    const confidence = Math.round(clamp(
      58 + availabilityRatio * 30 - sourcePenalty,
      35,
      92,
    ));
    const recommendations = buildRecommendations(telemetry, statuses, context, confidence);
    return {
      risk,
      critical,
      attention,
      confidence,
      statuses,
      recommendations,
      availableMetrics: available.length,
      totalMetrics: RISK_METRICS.length,
      validation: validateDecisionEngine(),
    };
  }

  function recommendationBase(metric, telemetry, confidence) {
    const guardrail = GUARDRAILS[metric];
    return {
      metric,
      before: telemetry[metric],
      target: guardrail.target,
      unit: guardrail.unit,
      confidence,
      evidence: guardrail.source,
      guardrail: guardrail.normal,
      status: "pending",
    };
  }

  function buildRecommendations(telemetry, statuses, context, confidence) {
    const recommendations = [];
    const add = (recommendation) => recommendations.push(recommendation);

    if (statuses.pressure.level === "CRITICAL" || statuses.pressure.level === "ATTENTION") {
      add({
        ...recommendationBase("pressure", telemetry, confidence),
        id: "pressure_recovery",
        category: "SEGURANÇA DO HABITAT",
        title: "Recuperar pressão interna",
        description: "Acionar o regulador e verificar estanqueidade antes de qualquer ajuste agronômico.",
        action: { actuator: "pressureRegulator", value: true },
        hardwareCommand: null,
        safety: "Intertravamento obrigatório; o ESP32 atual não controla pressurização.",
        affectedElement: "pressureValue",
      });
    }
    if (
      statuses.internalDoseMsvDay.level === "CRITICAL" ||
      (
        statuses.externalRadiationMsvDay.level !== "NORMAL" &&
        statuses.radiationTransmissionPct.level !== "NORMAL"
      )
    ) {
      add({
        ...recommendationBase("radiationTransmissionPct", telemetry, confidence),
        id: "radiation_shielding",
        category: "PROTEÇÃO RADIOLÓGICA",
        title: "Reforçar blindagem do habitat",
        description:
          "Radiação externa e transmissão elevadas exigem revisão das camadas de blindagem e da ocupação.",
        action: null,
        hardwareCommand: null,
        safety: "Ação de engenharia; não existe atuador de blindagem no hardware atual.",
        affectedElement: "radiationTransmissionValue",
      });
    }
    if (statuses.oxygenPct.level !== "NORMAL" && telemetry.oxygenPct < 20) {
      add({
        ...recommendationBase("oxygenPct", telemetry, confidence),
        id: "oxygen_support_review",
        category: "SUPORTE DE VIDA",
        title: "Revisar suporte de vida e O₂",
        description: "Verificar geração, mistura e recirculação de oxigênio da atmosfera fechada.",
        action: null,
        hardwareCommand: null,
        safety: "Confirmar a leitura com sensor redundante antes de qualquer correção.",
        affectedElement: "oxygenValue",
      });
    }
    if (statuses.temperature.level !== "NORMAL" && telemetry.temperature > 28) {
      add({
        ...recommendationBase("temperature", telemetry, confidence),
        id: "thermal_cooling",
        category: "CONTROLE TÉRMICO",
        title: "Ventilar e reduzir carga térmica",
        description: "Ativar ventilação por tempo limitado e reavaliar temperatura e VPD.",
        action: { actuator: "fan", value: true, durationSeconds: 30 },
        hardwareCommand: "PULSO_VENT=30",
        safety: "Pulso limitado a 30 s; reavaliação obrigatória após execução.",
        affectedElement: "tempValue",
      });
    }
    if (statuses.soilMoisture.level !== "NORMAL" && telemetry.soilMoisture < 40) {
      add({
        ...recommendationBase("soilMoisture", telemetry, confidence),
        id: "root_zone_irrigation",
        category: "ZONA RADICULAR",
        title: "Executar pulso de irrigação",
        description: "Aplicar um pulso curto, aguardar redistribuição capilar e medir novamente.",
        action: { actuator: "pump", value: true, durationSeconds: 12 },
        hardwareCommand: "PULSO_BOMBA=12",
        safety: "Bloqueado se o reservatório estiver vazio ou o sensor estiver indisponível.",
        affectedElement: "soilMoistureValue",
      });
    }
    if (statuses.humidity.level !== "NORMAL" && telemetry.humidity > 70) {
      add({
        ...recommendationBase("humidity", telemetry, confidence),
        id: "humidity_ventilation",
        category: "CONTROLE DE UMIDADE",
        title: "Reduzir umidade do ar",
        description: "Aumentar circulação para reduzir condensação e risco de troca gasosa deficiente.",
        action: { actuator: "fan", value: true, durationSeconds: 20 },
        hardwareCommand: "PULSO_VENT=20",
        safety: "Monitorar VPD para evitar ressecamento rápido.",
        affectedElement: "humidityValue",
      });
    }
    if (statuses.ppfd.level !== "NORMAL" && telemetry.ppfd < 120) {
      add({
        ...recommendationBase("ppfd", telemetry, Math.max(35, confidence - 12)),
        id: "lighting_recovery",
        category: "FOTOPERÍODO",
        title: "Recuperar iluminação fotossintética",
        description: "Acionar iluminação e confirmar PPFD com sensor PAR; lux é apenas uma aproximação.",
        action: { actuator: "light", value: true },
        hardwareCommand: "PULSO_LUZ=300",
        safety: "Não executar durante a fase escura programada.",
        affectedElement: "lightValue",
      });
    }
    if (statuses.co2Ppm.level !== "NORMAL" && statuses.co2Ppm.level !== "UNAVAILABLE") {
      add({
        ...recommendationBase("co2Ppm", telemetry, Math.max(35, confidence - 8)),
        id: "co2_atmosphere_adjustment",
        category: "ATMOSFERA",
        title: "Ajustar CO₂ do habitat",
        description:
          telemetry.co2Ppm < 600
            ? "Elevar CO₂ com controle fechado e sensor NDIR válido."
            : "Reduzir CO₂ por renovação controlada e revisar o balanço metabólico.",
        action: telemetry.co2Ppm < 600
          ? { actuator: "co2Injector", value: true }
          : { actuator: "fan", value: true, durationSeconds: 30 },
        hardwareCommand: null,
        safety: "O hardware atual não possui sensor nem injetor de CO₂.",
        affectedElement: "co2Value",
      });
    }
    if (statuses.dustIndex.level !== "NORMAL" && statuses.dustIndex.level !== "UNAVAILABLE") {
      add({
        ...recommendationBase("dustIndex", telemetry, confidence),
        id: "lunar_dust_maintenance",
        category: "POEIRA LUNAR",
        title: "Executar protocolo de remoção de poeira",
        description: "Limpar filtros, painéis, radiadores e vedações antes da próxima operação externa.",
        action: null,
        hardwareCommand: null,
        safety: "Evitar dispersão interna; registrar perda de eficiência do habitat.",
        affectedElement: "dustIndexValue",
      });
    }
    if (
      ["ATTENTION", "CRITICAL"].includes(statuses.waterTransportIndex.level) ||
      ["ATTENTION", "CRITICAL"].includes(statuses.nutrientTransportIndex.level)
    ) {
      add({
        ...recommendationBase("waterTransportIndex", telemetry, confidence),
        id: "transport_recovery",
        category: "TRANSPORTE RADICULAR",
        title: "Ajustar irrigação e substrato",
        description:
          "O transporte de água ou nutrientes está prejudicado; revisar pulsos, capilaridade, aeração e solução nutritiva.",
        action: { actuator: "pump", value: true, durationSeconds: 8 },
        hardwareCommand: "PULSO_BOMBA=8",
        safety: "Aplicar pulso curto e reavaliar umidade, drenagem e condutividade.",
        affectedElement: "waterTransportValue",
      });
    }
    if (
      statuses.growthVsPredictedPct.level !== "NORMAL" &&
      telemetry.growthVsPredictedPct < 90
    ) {
      add({
        ...recommendationBase("growthVsPredictedPct", telemetry, confidence),
        id: "growth_gap_review",
        category: "DESEMPENHO BIOLÓGICO",
        title: "Investigar crescimento abaixo do previsto",
        description:
          "Revisar luz, água, nutrientes, radiação e transporte antes de alterar a curva de colheita.",
        action: null,
        hardwareCommand: null,
        safety: "A comparação é modelada e deve ser interpretada com a incerteza do dataset integrado.",
        affectedElement: "growthComparisonValue",
      });
    }

    if (!recommendations.length) {
      add({
        id: "stable_monitoring",
        category: "MONITORAMENTO",
        title: "Manter setpoints atuais",
        description: "As variáveis disponíveis estão dentro dos guardrails. Continuar aquisição e observar tendências.",
        metric: "temperature",
        before: telemetry.temperature,
        target: telemetry.temperature,
        unit: "°C",
        confidence,
        evidence: "Guardrails SpaceFarm Box e disponibilidade atual dos sensores",
        guardrail: GUARDRAILS.temperature.normal,
        action: null,
        hardwareCommand: null,
        safety: "Nenhuma intervenção necessária.",
        affectedElement: "tempValue",
        status: "monitoring",
      });
    }
    return recommendations;
  }

  function applyHabitatRecommendation(habitat, recommendation, options = {}) {
    if (!recommendation?.action) return deriveTelemetry(habitat);
    const { actuator, value, durationSeconds } = recommendation.action;
    const previousAutomatic = habitat.actuators.automatic;
    let next = {
      ...habitat,
      actuators: {
        ...habitat.actuators,
        automatic: false,
        [actuator]: value,
      },
    };
    const durationHours = Math.max(
      Number(durationSeconds || 0) / 3600,
      actuator === "pressureRegulator" ? 0.5 : 0.08,
    );
    next = stepHabitat(next, {
      environmentId: options.environmentId || "moon",
      dtHours: durationHours,
      photoperiodHours: options.photoperiodHours ?? 16,
    });
    if (actuator === "pump") {
      next.soilMoisture = clamp(next.soilMoisture + 2.4, 0, 100);
      next.reservoir = clamp(next.reservoir - 0.7, 0, 100);
    } else if (actuator === "fan") {
      next.temperature += (23 - next.temperature) * 0.35;
      next.humidity = clamp(next.humidity - 1.2, 20, 95);
    } else if (actuator === "pressureRegulator") {
      next.pressure += (1013.25 - next.pressure) * 0.65;
    } else if (actuator === "light" && value) {
      next.ppfd = GUARDRAILS.ppfd.target;
      next.lux = next.ppfd / 0.015;
    }
    next.actuators = {
      ...next.actuators,
      automatic: previousAutomatic,
      [actuator]: durationSeconds ? false : value,
    };
    return deriveTelemetry(next, options.photoperiodHours ?? 16);
  }

  const DECISION_VALIDATION_CASES = [
    {
      name: "nominal",
      telemetry: createHabitatState(),
      expectedRisk: "NORMAL",
      expectedAction: "stable_monitoring",
    },
    {
      name: "critical_temperature",
      telemetry: createHabitatState({ temperature: 35 }),
      expectedRisk: "CRITICO",
      expectedAction: "thermal_cooling",
    },
    {
      name: "dry_root_zone",
      telemetry: createHabitatState({ soilMoisture: 20 }),
      expectedRisk: "CRITICO",
      expectedAction: "root_zone_irrigation",
    },
    {
      name: "low_pressure",
      telemetry: createHabitatState({ pressure: 880 }),
      expectedRisk: "CRITICO",
      expectedAction: "pressure_recovery",
    },
    {
      name: "high_humidity",
      telemetry: createHabitatState({ humidity: 75 }),
      expectedRisk: "ATENCAO",
      expectedAction: "humidity_ventilation",
    },
  ];

  function validateDecisionEngine() {
    const results = DECISION_VALIDATION_CASES.map((testCase) => {
      const assessment = assessTelemetryWithoutValidation(testCase.telemetry);
      const actions = assessment.recommendations.map((item) => item.id);
      return {
        name: testCase.name,
        passed:
          assessment.risk === testCase.expectedRisk &&
          actions.includes(testCase.expectedAction),
      };
    });
    return {
      type: "RULE_ENGINE_SCENARIO_VALIDATION",
      passed: results.filter((item) => item.passed).length,
      total: results.length,
      allPassed: results.every((item) => item.passed),
      results,
      limitation: "Valida decisões contra guardrails, não desfechos agronômicos em voo.",
    };
  }

  function assessTelemetryWithoutValidation(telemetry) {
    const statuses = Object.fromEntries(
      RISK_METRICS.map((metric) => [metric, variableStatus(metric, telemetry[metric])]),
    );
    const available = Object.values(statuses).filter((status) => status.level !== "UNAVAILABLE");
    const critical = available.filter((status) => status.level === "CRITICAL").length;
    const attention = available.filter((status) => status.level === "ATTENTION").length;
    const risk = critical > 0 || attention >= 2
      ? "CRITICO"
      : attention === 1
        ? "ATENCAO"
        : "NORMAL";
    return {
      risk,
      recommendations: buildRecommendations(telemetry, statuses, {}, 80),
    };
  }

  class EspSerialBridge {
    constructor(options = {}) {
      this.baudRate = options.baudRate || 115200;
      this.port = null;
      this.reader = null;
      this.writer = null;
      this.running = false;
      this.buffer = "";
      this.onTelemetry = options.onTelemetry || (() => {});
      this.onCommandAck = options.onCommandAck || (() => {});
      this.onStatus = options.onStatus || (() => {});
      this.onError = options.onError || (() => {});
    }

    static supported() {
      return typeof navigator !== "undefined" && "serial" in navigator;
    }

    async connect() {
      if (!EspSerialBridge.supported()) {
        throw new Error("Web Serial não está disponível neste navegador.");
      }
      this.port = await navigator.serial.requestPort();
      await this.port.open({ baudRate: this.baudRate });
      this.writer = this.port.writable.getWriter();
      this.running = true;
      this.onStatus({ connected: true, label: "ESP32 CONECTADO" });
      this.readLoop();
    }

    async readLoop() {
      const decoder = new TextDecoder();
      try {
        while (this.running && this.port?.readable) {
          this.reader = this.port.readable.getReader();
          try {
            while (this.running) {
              const { value, done } = await this.reader.read();
              if (done) break;
              this.buffer += decoder.decode(value, { stream: true });
              const lines = this.buffer.split(/\r?\n/);
              this.buffer = lines.pop() || "";
              lines.forEach((line) => this.consumeLine(line));
            }
          } finally {
            this.reader.releaseLock();
            this.reader = null;
          }
        }
      } catch (error) {
        if (this.running) this.onError(error);
      }
    }

    consumeLine(line) {
      const trimmed = String(line || "").trim();
      if (!trimmed.startsWith("{")) return;
      try {
        const payload = JSON.parse(trimmed);
        if (payload.tipo === "ACK_COMANDO") {
          this.onCommandAck(payload);
          return;
        }
        this.onTelemetry(payload);
      } catch (error) {
        this.onError(new Error(`JSON serial inválido: ${error.message}`));
      }
    }

    async send(command) {
      if (!this.writer) throw new Error("ESP32 não conectado.");
      const encoded = new TextEncoder().encode(`${String(command).trim()}\n`);
      await this.writer.write(encoded);
    }

    async disconnect() {
      this.running = false;
      if (this.reader) {
        try {
          await this.reader.cancel();
        } catch {}
      }
      if (this.writer) {
        this.writer.releaseLock();
        this.writer = null;
      }
      if (this.port) {
        await this.port.close();
        this.port = null;
      }
      this.onStatus({ connected: false, label: "SIMULADOR FÍSICO" });
    }
  }

  const api = {
    VERSION,
    SCHEMA_VERSION,
    GUARDRAILS,
    ENVIRONMENTS,
    clamp,
    saturationVaporPressureKpa,
    calculateVpd,
    calculateDli,
    luxToPpfd,
    externalTemperature,
    createHabitatState,
    stepHabitat,
    deriveTelemetry,
    normalizeEspTelemetry,
    variableStatus,
    agronomicSuitability,
    assessTelemetry,
    applyHabitatRecommendation,
    validateDecisionEngine,
    EspSerialBridge,
  };

  globalScope.SpaceFarmCore = api;
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
})(typeof window !== "undefined" ? window : globalThis);
