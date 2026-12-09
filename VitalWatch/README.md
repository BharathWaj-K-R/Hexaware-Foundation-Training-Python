# VitalWatch - Remote Patient Monitoring System

VitalWatch is a Python terminal application for a remote patient monitoring demonstration. The project is organized into focused packages for service contracts and implementations, domain entities, custom exceptions, tests, database utilities, and the live monitoring simulation.

> **Educational use only.** This application creates synthetic vital readings and a configurable demonstration score. It is not a medical device, is not clinically validated, and must never be used for diagnosis or treatment decisions.

## 1. Technology

- Python 3.13/3.14
- MySQL 8.0 for relational patient, ward, device, reading, alert and assignment data
- MongoDB 8.0 for document-based copies of vital-reading and alert events
- `mysql-connector-python`, `pymongo`, and `python-dotenv`
- Docker Compose for local databases

## 2. Project structure

```text
VitalWatch/
├── dao/
│   ├── IPatientService.py
│   ├── PatientServiceImpl.py
│   ├── IDeviceService.py
│   ├── DeviceServiceImpl.py
│   ├── IMonitoringService.py
│   ├── MonitoringServiceImpl.py
│   ├── IAlertService.py
│   ├── AlertServiceImpl.py
│   ├── ICareTeamService.py
│   └── CareTeamServiceImpl.py
├── entity/
│   ├── Patient.py
│   ├── Ward.py
│   ├── Device.py
│   ├── VitalReading.py
│   ├── Alert.py
│   └── CareTeamAssignment.py
├── exception/
│   ├── DatabaseConnectionException.py
│   ├── PatientNotFoundException.py
│   ├── DeviceNotFoundException.py
│   ├── DeviceOfflineException.py
│   ├── AlertNotFoundException.py
│   └── ValidationException.py
├── test/
│   └── TestVitalWatch.py
├── util/
│   ├── DBConnUtil.py
│   ├── MongoDBConnUtil.py
│   └── PropertyUtil.py
├── simulation/
│   └── LiveMonitoringDemo.py
├── MainModule.py
├── VitalWatch.sql
├── VitalWatchMongo.js
├── docker-compose.yml
├── .env
├── .env.example
├── requirements.txt
├── Start-VitalWatch.ps1
├── Stop-VitalWatch.ps1
├── Test-VitalWatch.ps1
└── README.md
```

The `simulation/` package contains the threaded producer, bounded queue, and worker implementation required for the live monitoring demonstration.

## 3. Database responsibilities

**MySQL (`VitalWatchDB`) is the relational source of truth.** It contains six tables:

1. `Ward`
2. `Patient`
3. `Device`
4. `VitalReading`
5. `Alert`
6. `CareTeamAssignment`

The SQL seed creates 10 wards, 20 patients, 20 devices, 200 vital readings, 20 alerts and 20 care-team assignments. Inserts use explicit IDs and `INSERT IGNORE`, so re-running the seed does not duplicate those sample rows.

**MongoDB (`VitalWatchMongo`) is the event/audit copy.** It contains:

- `vital_readings`: one document per vital reading event
- `alerts`: one document per alert, updated as the alert is acknowledged or resolved

On application startup, existing MySQL vital readings and alerts are synchronized into MongoDB using stable event IDs. Re-running startup updates existing event documents instead of inserting duplicate copies.

This is a simple two-database demonstration, not a distributed transaction system. MySQL commits first; if the MongoDB event copy fails after a successful SQL commit, the application prints a warning and retains the authoritative SQL record.

## 4. Configuration

The provided `.env` is preconfigured for the local demo using the password supplied by the project owner. Do not commit `.env` or reuse this demo credential in production. `.env.example` is the safe template.

Ports are selected to avoid the commonly occupied native Windows database ports:

- MySQL host port: `3307` -> container port `3306`
- MongoDB host port: `27018` -> container port `27017`

MongoDB URI is built from the username, password, host and port in `.env`; no URI edit is needed.

## 5. Important first start when replacing the earlier VitalWatch project

The new Compose file reuses the existing Docker volume names:

- `vitalwatch_vitalwatch_mysql_data`
- `vitalwatch_vitalwatch_mongo_data`

This is intentional so existing database records remain available.

1. Stop the old application with `Ctrl+C` if it is running.
2. In the old VitalWatch folder, run `docker compose down` (do **not** add `-v`). This removes the old containers/network but keeps database volumes.
3. Extract this ZIP to a new folder, for example `D:\Downloads\VitalWatch_Project`.
4. Open PowerShell in the extracted folder.
5. Install Python packages:

   ```powershell
   py -m pip install -r requirements.txt
   ```

6. Start databases and application:

   ```powershell
   docker compose up -d --wait
   py MainModule.py
   ```

   Or use the helper:

   ```powershell
   .\Start-VitalWatch.ps1
   ```

If the Docker volumes already exist, MySQL/MongoDB initialization scripts are not replayed by Docker. The current project database is expected to already contain the six MySQL tables; the application creates the MongoDB event collections and their indexes at startup. The previous embedded MongoDB `patients` collection is left untouched. The application uses `vital_readings` and `alerts` as event/audit collections, populated from the MySQL source of truth. The root-level `VitalWatch.sql` and `VitalWatchMongo.js` scripts are available for a new empty volume.

## 6. Main menu

| Option | Operation |
|---:|---|
| 1 | View wards |
| 2 | Register patient |
| 3 | View patients |
| 4 | Assign monitoring device |
| 5 | View devices |
| 6 | Record vital reading |
| 7 | View patient vital history |
| 8 | Calculate Early Warning Score and create an alert when threshold is reached |
| 9 | View clinical alerts |
| 10 | Acknowledge alert |
| 11 | Resolve alert |
| 12 | Assign nurse to patient |
| 13 | View ward analytics |
| 14 | Start 300-patient live monitoring demonstration |
| 15 | Check device disconnection |
| 16 | View MongoDB audit counts |
| 0 | Exit |

## 7. Early Warning Score used in this demo

The score is deliberately small and configurable. It uses the latest reading of each vital type:

- Heart rate below 50 or above 110: 1 point; below 40 or 130 and above: 2 points.
- SpO2 below 94: 1 point; below 90: 2 points.
- Temperature below 36.0 or above 37.9: 1 point; below 35.0 or 39.0 and above: 2 points.

Severity is Low (0-1), Medium (2), High (3-4), Critical (5+). A new alert is created when the total score reaches 2. An existing Open/Acknowledged alert prevents duplicate open alerts for the same patient.

These values are demonstration settings, not NEWS2 and not a clinically validated scoring protocol.

## 8. Live monitoring demonstration

Menu option 14 prepares or reuses 300 `LoadTest### Demo` patients and ensures each has an active device. It marks prior open/acknowledged alerts for this generated demo cohort as Resolved; it does not delete them or touch ordinary patient alerts.

- 300 producer threads represent 300 simulated patients.
- Each producer creates a reading every 2-3 seconds.
- A bounded `queue.Queue` buffers the events.
- Six worker threads persist events, calculate scores, and create alerts.
- MySQL stores each reading and alert as relational records.
- MongoDB stores the corresponding event/audit documents.
- The simulation reports processed readings, dropped queue events, alerts created, and average/maximum measured producer-to-alert latency.
- It compares the maximum observed alert latency with the 5-second target.

The 5-second result is an observed measurement on the current PC, not a guaranteed property. Performance depends on Docker CPU/memory, database storage, and machine load.

## 9. Device disconnection

Menu option 15 checks the latest MySQL reading time for each device:

- `CONNECTED`: active device with a reading in the last 5 minutes
- `DISCONNECTED`: active device whose last reading is older than 5 minutes
- `NO DATA YET`: active device with no reading
- `INACTIVE` or `MAINTENANCE`: device status is not active

The check does not change a device's stored status. A device can resume sending readings without manual reactivation.

## 10. Testing

Run the unit tests:

```powershell
py -m unittest discover -s test -p "Test*.py" -v
```

or:

```powershell
.\Test-VitalWatch.ps1
```

The included unit tests cover reading validation, normal EWS values, critical EWS values, and selecting the most recent reading per vital type. They do not require a running database.

Database verification:

```powershell
docker compose ps
docker compose exec mysql mysql -uvitalwatch -p -D VitalWatchDB -e "SHOW TABLES; SELECT COUNT(*) AS Patients FROM Patient; SELECT COUNT(*) AS Readings FROM VitalReading;"
docker compose exec mongodb mongosh --username vitalwatch_admin --password --authenticationDatabase admin --eval "db.getSiblingDB('VitalWatchMongo').vital_readings.countDocuments({})"
```

## 11. Stop the project

```powershell
.\Stop-VitalWatch.ps1
```

This stops containers and preserves database volumes. `docker compose down -v` deletes the volumes and must not be used unless you intentionally want to erase local database data.

## 12. Known boundaries

- Terminal-only interface; no web dashboard.
- Nurse identifiers are entered manually; no nurse authentication module is included.
- No patient deletion workflow is exposed because the tables use foreign-key relationships and this is a monitoring demonstration.
- MySQL is authoritative; MongoDB is the corresponding event/audit copy.
- EWS thresholds are educational only and require clinical governance before any real-world use.
- The load test is designed for local demonstration. Validate its latency on the actual demonstration computer before claiming it meets the target.
