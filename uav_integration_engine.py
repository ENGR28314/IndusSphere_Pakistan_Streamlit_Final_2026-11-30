"""
UAV & Drone Telemetry Integration Engine for IndusSphere.

Bridges high-resolution aerial remote sensing (thermal, multispectral, LiDAR,
optical) and mobile RF relay payloads with IndusSphere's core SEBAL, IWT,
irrigation, hydrology, energy, mining, and telemetry engines.
"""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
import math
from typing import Any, Dict, List, Optional


class DronePayloadType(str, Enum):
    MULTISPECTRAL = "multispectral"
    RADIOMETRIC_THERMAL = "radiometric_thermal"
    LIDAR = "lidar"
    HYPERSPECTRAL = "hyperspectral"
    OPTICAL_RGB = "optical_rgb"
    SURFACE_VELOCIMETRY_RADAR = "surface_velocimetry_radar"
    RF_TELEMETRY_RELAY = "rf_telemetry_relay"


class TargetDomain(str, Enum):
    SEBAL_VALIDATION = "sebal_validation"
    IRRIGATION_SHORTFALL = "irrigation_shortfall"
    IWT_COMPLIANCE = "iwt_compliance"
    HYDROLOGY_FLOOD = "hydrology_flood"
    WATER_QUALITY = "water_quality"
    SOLAR_ENERGY = "solar_energy"
    MINING_ORCHARDS = "mining_orchards"
    FOREST_DESERT_PARKS = "forest_desert_parks"
    TELECOM_RELAY = "telecom_relay"
    GEO_ESG_SIMULATION = "geo_esg_simulation"


@dataclass
class UAVFlightMetadata:
    flight_id: str
    platform_model: str
    operator_agency: str
    payload_type: DronePayloadType
    latitude: float
    longitude: float
    altitude_agl_m: float
    gsd_cm_per_px: float
    timestamp_utc: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    basin_zone: str = "Indus Basin"
    compliance_clearance_id: Optional[str] = None

    def compute_audit_hash(self) -> str:
        """Generates a deterministic SHA-256 fingerprint for IWT & ESG evidence chains."""
        raw = (
            f"{self.flight_id}|{self.platform_model}|{self.payload_type.value}|"
            f"{self.latitude:.6f}|{self.longitude:.6f}|{self.timestamp_utc}"
        )
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()


@dataclass
class UAVSensorObservation:
    metadata: UAVFlightMetadata
    domain: TargetDomain
    metrics: Dict[str, Any]
    notes: str = ""


class UAVIntegrationEngine:
    """
    Processes UAV observations and outputs standardized payloads ready for
    consumption by IndusSphere domain engines.
    """

    def __init__(self) -> None:
        self.observation_log: List[UAVSensorObservation] = []

    def ingest_observation(self, observation: UAVSensorObservation) -> Dict[str, Any]:
        """Registers an observation and routes it to the appropriate domain adapter."""
        self.observation_log.append(observation)

        handlers = {
            TargetDomain.SEBAL_VALIDATION: self._process_sebal_calibration,
            TargetDomain.IRRIGATION_SHORTFALL: self._process_irrigation_diagnostics,
            TargetDomain.IWT_COMPLIANCE: self._process_iwt_evidence,
            TargetDomain.HYDROLOGY_FLOOD: self._process_hydrology_flood,
            TargetDomain.WATER_QUALITY: self._process_water_quality,
            TargetDomain.SOLAR_ENERGY: self._process_solar_inspection,
            TargetDomain.MINING_ORCHARDS: self._process_mining_and_orchards,
            TargetDomain.FOREST_DESERT_PARKS: self._process_ecosystems,
            TargetDomain.TELECOM_RELAY: self._process_telecom_relay,
            TargetDomain.GEO_ESG_SIMULATION: self._process_geo_esg,
        }

        handler = handlers.get(observation.domain)
        if handler is None:
            raise ValueError(f"Unsupported target domain: {observation.domain}")

        result = handler(observation)
        result["flight_id"] = observation.metadata.flight_id
        result["audit_hash"] = observation.metadata.compute_audit_hash()
        result["gsd_cm"] = observation.metadata.gsd_cm_per_px
        return result

    def _process_sebal_calibration(self, obs: UAVSensorObservation) -> Dict[str, Any]:
        uav_et_mm = float(obs.metrics.get("uav_et_actual_mm_day", 0.0))
        sat_et_mm = float(obs.metrics.get("satellite_et_actual_mm_day", 0.0))
        surface_temp_k = float(obs.metrics.get("radiometric_lst_k", 300.0))
        ndvi_mean = float(obs.metrics.get("ndvi_mean", 0.0))

        bias_mm = uav_et_mm - sat_et_mm
        rel_error_pct = (abs(bias_mm) / uav_et_mm * 100.0) if uav_et_mm > 0 else 0.0

        return {
            "target_module": "sebal_validation / sebal_upload_analytics",
            "uav_et_actual_mm_day": round(uav_et_mm, 3),
            "satellite_et_actual_mm_day": round(sat_et_mm, 3),
            "et_bias_mm_day": round(bias_mm, 3),
            "relative_error_pct": round(rel_error_pct, 2),
            "radiometric_lst_k": round(surface_temp_k, 2),
            "ndvi_mean": round(ndvi_mean, 4),
            "calibration_status": "RECALIBRATE_NEEDED" if rel_error_pct > 12.0 else "WITHIN_TOLERANCE",
        }

    def _process_irrigation_diagnostics(self, obs: UAVSensorObservation) -> Dict[str, Any]:
        canal_length_km = float(obs.metrics.get("surveyed_canal_km", 0.0))
        thermal_seepage_zones = int(obs.metrics.get("thermal_seepage_anomalies", 0))
        unauthorized_cuts = int(obs.metrics.get("unauthorized_outlets_detected", 0))
        crop_water_stress_index = float(obs.metrics.get("cwsi_mean", 0.0))

        estimated_loss_cusecs = (thermal_seepage_zones * 1.8) + (unauthorized_cuts * 4.5)

        return {
            "target_module": "irrigation_shortfall / crop_water_engine",
            "surveyed_canal_km": canal_length_km,
            "thermal_seepage_anomalies": thermal_seepage_zones,
            "unauthorized_outlets_detected": unauthorized_cuts,
            "estimated_unaccounted_loss_cusecs": round(estimated_loss_cusecs, 2),
            "crop_water_stress_index": round(crop_water_stress_index, 3),
            "priority_action": "DISPATCH_FIELD_TEAM" if unauthorized_cuts > 0 or estimated_loss_cusecs > 10 else "MONITOR",
        }

    def _process_iwt_evidence(self, obs: UAVSensorObservation) -> Dict[str, Any]:
        structure_name = str(obs.metrics.get("structure_name", "Unspecified Infrastructure"))
        river_name = str(obs.metrics.get("river_name", "Indus Tributary"))
        observed_pondage_mcm = float(obs.metrics.get("lidar_pondage_mcm", 0.0))
        treaty_limit_mcm = float(obs.metrics.get("treaty_max_pondage_mcm", 0.0))
        spillway_gates_open = int(obs.metrics.get("spillway_gates_open", 0))

        excess_mcm = max(0.0, observed_pondage_mcm - treaty_limit_mcm)

        return {
            "target_module": "iwt_evidence_engine / iwt_compliance_engine",
            "structure_name": structure_name,
            "river_name": river_name,
            "observed_pondage_mcm": round(observed_pondage_mcm, 3),
            "treaty_max_pondage_mcm": round(treaty_limit_mcm, 3),
            "pondage_exceedance_mcm": round(excess_mcm, 3),
            "spillway_gates_open": spillway_gates_open,
            "compliance_flag": "POTENTIAL_VIOLATION" if excess_mcm > 0 else "COMPLIANT",
            "cryptographic_chain_hash": obs.metadata.compute_audit_hash(),
        }

    def _process_hydrology_flood(self, obs: UAVSensorObservation) -> Dict[str, Any]:
        surface_velocity_mps = float(obs.metrics.get("surface_velocity_mps", 0.0))
        channel_cross_section_m2 = float(obs.metrics.get("cross_section_area_m2", 0.0))
        alpha_coeff = float(obs.metrics.get("velocity_index_coeff", 0.85))
        inundated_area_sqkm = float(obs.metrics.get("inundated_area_sqkm", 0.0))
        embankment_breaches = int(obs.metrics.get("embankment_breaches", 0))

        discharge_cumecs = surface_velocity_mps * alpha_coeff * channel_cross_section_m2

        return {
            "target_module": "hydrology_engine / flood_engine / hydraulic_model",
            "estimated_discharge_cumecs": round(discharge_cumecs, 2),
            "inundated_area_sqkm": round(inundated_area_sqkm, 3),
            "embankment_breaches_detected": embankment_breaches,
            "flood_alert_level": "CRITICAL" if embankment_breaches > 0 or discharge_cumecs > 8500 else "ELEVATED",
        }

    def _process_water_quality(self, obs: UAVSensorObservation) -> Dict[str, Any]:
        turbidity_ntu = float(obs.metrics.get("hyperspectral_turbidity_ntu", 0.0))
        chlorophyll_ug_l = float(obs.metrics.get("chlorophyll_a_ug_l", 0.0))
        effluent_plumes = int(obs.metrics.get("industrial_plumes_detected", 0))

        return {
            "target_module": "water_quality_analytics / soil_environment",
            "turbidity_ntu": round(turbidity_ntu, 2),
            "chlorophyll_a_ug_l": round(chlorophyll_ug_l, 2),
            "industrial_plumes_detected": effluent_plumes,
            "algal_bloom_risk": "HIGH" if chlorophyll_ug_l > 30.0 else "LOW",
        }

    def _process_solar_inspection(self, obs: UAVSensorObservation) -> Dict[str, Any]:
        plant_name = str(obs.metrics.get("plant_name", "Unknown Plant"))
        hotspot_panels = int(obs.metrics.get("thermal_hotspot_panels", 0))
        offline_strings = int(obs.metrics.get("offline_inverter_strings", 0))
        estimated_mw_loss = float(obs.metrics.get("estimated_mw_loss", 0.0))

        return {
            "target_module": "solar_projects / china_hydropower",
            "plant_name": plant_name,
            "thermal_hotspot_panels": hotspot_panels,
            "offline_inverter_strings": offline_strings,
            "estimated_generation_loss_mw": round(estimated_mw_loss, 3),
        }

    def _process_mining_and_orchards(self, obs: UAVSensorObservation) -> Dict[str, Any]:
        extracted_volume_m3 = float(obs.metrics.get("lidar_excavation_m3", 0.0))
        slope_displacement_cm = float(obs.metrics.get("slope_displacement_cm", 0.0))
        orchard_canopy_health_idx = float(obs.metrics.get("orchard_ndre_index", 0.0))

        return {
            "target_module": "mining_dryfruit",
            "excavated_volume_m3": round(extracted_volume_m3, 1),
            "slope_stability_alert": slope_displacement_cm > 5.0,
            "orchard_canopy_health_index": round(orchard_canopy_health_idx, 3),
        }

    def _process_ecosystems(self, obs: UAVSensorObservation) -> Dict[str, Any]:
        canopy_cover_pct = float(obs.metrics.get("canopy_cover_pct", 0.0))
        dune_advance_m = float(obs.metrics.get("dune_shift_meters", 0.0))
        fire_hotspots = int(obs.metrics.get("thermal_fire_spots", 0))

        return {
            "target_module": "forest_data / desert_map_engine / park_data",
            "canopy_cover_pct": round(canopy_cover_pct, 2),
            "dune_advance_meters": round(dune_advance_m, 2),
            "active_fire_hotspots": fire_hotspots,
        }

    def _process_telecom_relay(self, obs: UAVSensorObservation) -> Dict[str, Any]:
        station_id = str(obs.metrics.get("scada_station_id", "WAPDA-GAUGE-01"))
        uplink_rssi_dbm = float(obs.metrics.get("uplink_rssi_dbm", -95.0))
        packets_relayed = int(obs.metrics.get("packets_relayed", 0))
        hf_backup_active = bool(obs.metrics.get("wapda_hf_radio_bridge", False))

        return {
            "target_module": "telemetry_engine / telecom_network_engine",
            "scada_station_id": station_id,
            "uplink_rssi_dbm": uplink_rssi_dbm,
            "packets_relayed": packets_relayed,
            "wapda_hf_radio_bridge_active": hf_backup_active,
            "link_quality": "GOOD" if uplink_rssi_dbm > -80.0 else "MARGINAL",
        }

    def _process_geo_esg(self, obs: UAVSensorObservation) -> Dict[str, Any]:
        baseline_uncertainty = float(obs.metrics.get("prior_uncertainty_std", 1.0))
        gsd_m = max(0.01, obs.metadata.gsd_cm_per_px / 100.0)
        posterior_uncertainty = baseline_uncertainty * min(1.0, math.sqrt(gsd_m / 10.0))

        return {
            "target_module": "geographic_intelligence / monte_carlo_engine / esg_engine",
            "coordinates": [obs.metadata.latitude, obs.metadata.longitude],
            "prior_uncertainty_std": round(baseline_uncertainty, 4),
            "uav_calibrated_uncertainty_std": round(posterior_uncertainty, 4),
            "esg_audit_verified": True,
        }

    def export_summary_json(self) -> str:
        """Exports all ingested UAV observations as a formatted JSON string."""
        serializable = [
            {
                "metadata": asdict(item.metadata),
                "domain": item.domain.value,
                "metrics": item.metrics,
                "notes": item.notes,
            }
            for item in self.observation_log
        ]
        return json.dumps(serializable, indent=2, default=str)
