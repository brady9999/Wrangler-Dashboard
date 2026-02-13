import obd
import time

latest_obd = {
    "vin": "--",
    "ecu_id": "--",
    "cal_id": "--",
    "rpm": 0,
    "engine_load": 0,
    "throttle": 0,
    "coolant_temp": 0,
    "intake_temp": 0,
    "speed": 0,
    "o2_sensor": 0,
    "cat_temp": 0,
    "evap_pressure": 0,
    "distance_start": 0,
    "distance_mil": 0,
    "run_time": 0,
    "idle_time": 0,
    "voltage": 0,
    "charging": "--",
    "instant_l100": 0
}

def start_obd_reader():
    global latest_obd

    connection = obd.OBD(read_only=True)

    while True:
        try:
            latest_obd["rpm"] = connection.query(obd.commands.RPM).value.magnitude
            latest_obd["engine_load"] = connection.query(obd.commands.ENGINE_LOAD).value.magnitude
            latest_obd["throttle"] = connection.query(obd.commands.THROTTLE_POS).value.magnitude
            latest_obd["coolant_temp"] = connection.query(obd.commands.COOLANT_TEMP).value.magnitude
            latest_obd["intake_temp"] = connection.query(obd.commands.INTAKE_TEMP).value.magnitude
            latest_obd["speed"] = connection.query(obd.commands.SPEED).value.to("km/h").magnitude
            latest_obd["o2_sensor"] = connection.query(obd.commands.O2_S1_WR_CURRENT).value.magnitude if connection.query(obd.commands.O2_S1_WR_CURRENT).value else 0
            latest_obd["cat_temp"] = connection.query(obd.commands.CATALYST_TEMP_B1S1).value.magnitude if connection.query(obd.commands.CATALYST_TEMP_B1S1).value else 0
            latest_obd["evap_pressure"] = connection.query(obd.commands.EVAPORATIVE_PURGE).value.magnitude if connection.query(obd.commands.EVAPORATIVE_PURGE).value else 0
            latest_obd["distance_start"] = connection.query(obd.commands.DISTANCE_SINCE_DTC_CLEAR).value.magnitude
            latest_obd["distance_mil"] = connection.query(obd.commands.DISTANCE_W_MIL).value.magnitude
            latest_obd["run_time"] = connection.query(obd.commands.RUN_TIME).value.magnitude
            latest_obd["voltage"] = round(connection.query(obd.commands.CONTROL_MODULE_VOLTAGE).value.magnitude, 2)

            # VIN / ECU / CAL ID (Mode 09)
            vin = connection.query(obd.commands.VIN)
            if vin.value:
                latest_obd["vin"] = vin.value

            ecu = connection.query(obd.commands.ECU_NAME)
            if ecu.value:
                latest_obd["ecu_id"] = ecu.value

            cal = connection.query(obd.commands.CAL_ID)
            if cal.value:
                latest_obd["cal_id"] = cal.value

            # Simple fuel economy estimate
            if latest_obd["speed"] > 0:
                latest_obd["instant_l100"] = round((latest_obd["rpm"] / 1000) * 2, 1)
            else:
                latest_obd["instant_l100"] = 0

        except Exception as e:
            print("OBD error:", e)

        time.sleep(0.2)