from uav_integration_engine import (
    DronePayloadType,
    TargetDomain,
    UAVFlightMetadata,
    UAVIntegrationEngine,
    UAVSensorObservation,
)


def test_sebal_and_iwt_uav_ingestion():
    engine = UAVIntegrationEngine()

    sebal_obs = UAVSensorObservation(
        metadata=UAVFlightMetadata(
            flight_id="UAV-PK-001",
            platform_model="DJI Matrice 350 RTK",
            operator_agency="IndusSphere Field Unit",
            payload_type=DronePayloadType.RADIOMETRIC_THERMAL,
            latitude=30.1575,
            longitude=71.5249,
            altitude_agl_m=120.0,
            gsd_cm_per_px=3.5,
        ),
        domain=TargetDomain.SEBAL_VALIDATION,
        metrics={
            "uav_et_actual_mm_day": 5.4,
            "satellite_et_actual_mm_day": 4.6,
            "radiometric_lst_k": 304.2,
            "ndvi_mean": 0.68,
        },
    )

    sebal_res = engine.ingest_observation(sebal_obs)
    assert sebel_res["calibration_status"] == "RECALIBRATE_NEEDED"
    assert sebel_res["et_bias_mm_day"] == 0.8

    iwt_obs = UAVSensorObservation(
        metadata=UAVFlightMetadata(
            flight_id="UAV-IWT-002",
            platform_model="Fixed-Wing VTOL LiDAR",
            operator_agency="PCIW Technical Wing",
            payload_type=DronePayloadType.LIDAR,
            latitude=33.1480,
            longitude=75.7740,
            altitude_agl_m=250.0,
            gsd_cm_per_px=5.0,
        ),
        domain=TargetDomain.IWT_COMPLIANCE,
        metrics={
            "structure_name": "Baglihar HEP",
            "river_name": "Chenab",
            "lidar_pondage_mcm": 39.2,
            "treaty_max_pondage_mcm": 37.56,
            "spillway_gates_open": 2,
        },
    )

    iwt_res = engine.ingest_observation(iwt_obs)
    assert iwt_res["compliance_flag"] == "POTENTIAL_VIOLATION"
    assert len(iwt_res["cryptographic_chain_hash"]) == 64
