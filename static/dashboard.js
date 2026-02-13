// =====================================================
// GLOBAL STATE
// =====================================================

let gpsMap = null;
let gpsMarker = null;

let lastOBDData = null;
let lastGPSData = null;


// =====================================================
// INTERNET STATUS
// =====================================================

async function updateInternetStatus() {
    try {
        const res = await fetch("/api/status/internet");
        const data = await res.json();

        const el = document.getElementById("internet_status");
        if (!el) return;

        if (data.online) {
            el.innerText = "Online";
            el.style.color = "limegreen";
        } else {
            el.innerText = "Offline";
            el.style.color = "red";
        }

    } catch (err) {
        console.log("Internet status check failed:", err);
    }
}


// =====================================================
// SNAPSHOT SAVING
// =====================================================

async function saveSnapshot(errorMessage) {
    try {
        await fetch("/api/snapshot", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                error: errorMessage,
                gps: lastGPSData || {},
                obd: lastOBDData || {}
            })
        });

        console.log("Snapshot saved:", errorMessage);

    } catch (err) {
        console.log("Snapshot failed:", err);
    }
}


// =====================================================
// UPDATE OBD DATA
// =====================================================

async function updateOBD() {
    try {
        const res = await fetch("/api/obd");
        const d = await res.json();

        // Vehicle Details
        document.getElementById("vin").innerText = d.vin ?? "--";
        document.getElementById("ecu_id").innerText = d.ecu_id ?? "--";
        document.getElementById("cal_id").innerText = d.cal_id ?? "--";

        // Engine Performance
        document.getElementById("rpm").innerText = d.rpm ?? "--";
        document.getElementById("engine_load").innerText = d.engine_load ?? "--";
        document.getElementById("throttle").innerText = d.throttle ?? "--";
        document.getElementById("coolant_temp").innerText = (d.coolant_temp ?? "--") + " °C";
        document.getElementById("intake_temp").innerText = (d.intake_temp ?? "--") + " °C";

        // Fuel Economy
        document.getElementById("instant_l100").innerText = d.instant_l100 ?? "--";
        document.getElementById("o2_S").innerText = d.o2_sensor ?? "--";
        document.getElementById("cat_temp").innerText = (d.cat_temp ?? "--") + " °C";
        document.getElementById("evap_pressure").innerText = d.evap_pressure ?? "--";

        // Vehicle Motion
        document.getElementById("speed").innerText = (d.speed ?? "--") + " km/h";
        document.getElementById("distance_start").innerText = (d.distance_start ?? "--") + " km";
        document.getElementById("distance_mil").innerText = (d.distance_mil ?? "--") + " km";

        // Driving Data
        document.getElementById("run_time").innerText = (d.run_time ?? "--") + " min";
        document.getElementById("idle_time").innerText = (d.idle_time ?? "--") + " min";

        // Electrical Info
        document.getElementById("voltage").innerText = (d.voltage ?? "--") + " V";
        document.getElementById("charging").innerText = d.charging ?? "--";

        // Save for snapshot system
        lastOBDData = d;

        // Critical event detection
        if (d.coolant_temp > 115) {
            saveSnapshot("Coolant temperature critical");
        }

    } catch (err) {
        console.log("OBD update failed:", err);
    }
}


// =====================================================
// UPDATE GPS DATA
// =====================================================

async function updateGPS() {
    try {
        const res = await fetch("/api/gps");
        const data = await res.json();

        // Update UI
        document.getElementById("trip_km").innerText = data.trip_km + " km";

        // Update map
        if (gpsMarker) {
            gpsMarker.setLatLng([data.lat, data.lon]);
            gpsMap.setView([data.lat, data.lon]);
        }

        // Save for snapshot system
        lastGPSData = data;

    } catch (err) {
        console.log("GPS update failed:", err);
    }
}


// =====================================================
// MAP INITIALIZATION
// =====================================================

window.addEventListener("load", function () {
    gpsMap = L.map("gps_map").setView([49.8951, -97.1384], 13);

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png")
        .addTo(gpsMap);

    gpsMarker = L.marker([49.8951, -97.1384]).addTo(gpsMap);
});


// =====================================================
// MAIN UPDATE LOOP
// =====================================================

function updateAll() {
    updateOBD();
    updateGPS();
    updateInternetStatus();
}

// Run twice per second
setInterval(updateAll, 500);

// Run immediately on load
updateAll();