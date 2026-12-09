# VitalWatch - Detailed Implementation and Demonstration Report

**Project type:** Python terminal-based remote patient monitoring simulation  
**Database stack:** MySQL 8.0 + MongoDB 8.0  
**Prepared:** 9 December 2026

> **Safety notice:** VitalWatch is an educational software simulation. Its readings are synthetic and its Early Warning Score (EWS) is a configurable demonstration rule, not a clinically validated score. It must not be used for diagnosis, triage, treatment, or real patient-care decisions.

## 1. Executive summary

VitalWatch demonstrates a remote patient-monitoring workflow using Python, MySQL, MongoDB, Docker Compose, and a terminal menu. Its implementation is organized into service contracts and service implementation classes, entity classes, custom exceptions, database utilities, tests, a monitoring simulation package, and a root-level main module.

MySQL is the relational source of truth for the six required entities. MongoDB stores event-oriented copies of vital readings and alerts. A startup synchronization copies existing MySQL event rows into MongoDB using stable IDs, so the MongoDB audit collections are populated even when the SQL database already contains seed data.

The application supports patient registration, device assignment, vital reading entry, history display, EWS calculation, alerts, acknowledgement, resolution, nurse assignment, ward analytics, device-disconnect checking, and a 300-patient threaded simulation.

## 2. Application architecture

The application uses a small, layered Python structure:

- `dao/`: service contracts and concrete service implementation classes.
- `entity/`: plain domain objects with constructors, validation, and readable string representations.
- `exception/`: custom exceptions for database, validation, and domain errors.
- `test/`: automated tests for entity validation and monitoring calculations.
- `util/`: database connection and configuration helpers.
- `simulation/`: the producer, bounded queue, worker, and latency-measurement workflow.
- `MainModule.py`: creates service objects, displays the menu, invokes operations, handles input/errors, and closes connections.

`MainModule.py` creates the service objects once and passes user selections to their methods. Service implementations use `DBConnUtil` for MySQL and `MongoDBConnUtil` for MongoDB. Both connection utilities read settings through `PropertyUtil`. This keeps database configuration in one place and avoids machine-specific absolute paths.

The `I...Service.py` files define the public operations for each service. The matching `...ServiceImpl.py` files contain the SQL and MongoDB operations. The `simulation/` package contains the threaded event-generation workflow needed for the live monitoring demonstration.

## 3. Project structure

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

## 4. Module responsibilities

| Module | Responsibility |
|---|---|
| `MainModule.py` | Creates service objects, displays menu, gets input, invokes methods, handles errors, closes connections. |
| `PatientServiceImpl.py` | Patient registration, patient lookup/list, ward listing, idempotent load-test patient creation. |
| `DeviceServiceImpl.py` | Device assignment, lookup/list/status, ensure one active device per load-test patient. |
| `MonitoringServiceImpl.py` | Validate and store readings, copy events to MongoDB, get history, compute EWS, check device freshness. |
| `AlertServiceImpl.py` | Create threshold alerts, prevent duplicate active alerts, list/acknowledge/resolve alerts, mirror alert state to MongoDB. |
| `CareTeamServiceImpl.py` | Assign nurse IDs to active patients and list assignments. |
| `Patient.py`, `Device.py`, etc. | Hold domain data and simple validation/representation; no database queries. |
| `PropertyUtil.py` | Reads `.env` and supplies database, EWS, and simulation configuration. |
| `DBConnUtil.py` | Creates MySQL connections and tests connectivity. |
| `MongoDBConnUtil.py` | Creates MongoDB clients, selects the database, initializes collections/indexes safely. |
| `LiveMonitoringDemo.py` | Creates synthetic patients/devices, launches producers, queues readings, runs worker threads, reports latency. |

### Why the interfaces are present

The `I...Service.py` classes define the public methods for each service. Their matching `...ServiceImpl.py` classes contain the actual SQL/MongoDB operations. This keeps the interface separate from implementation without adding a repository factory or extra service layers.

## 5. Application architecture and data flow

```text
MainModule.py
    |
    +--> PatientServiceImpl ----+
    +--> DeviceServiceImpl -----+----> DBConnUtil ----> MySQL / VitalWatchDB
    +--> MonitoringServiceImpl -+             |
    +--> AlertServiceImpl ------+             +----> PropertyUtil (.env)
    +--> CareTeamServiceImpl ---+
                |
                +--------------------> MongoDBConnUtil ----> MongoDB / VitalWatchMongo

LiveMonitoringDemo.py
    |
    +--> 300 patient producers
    +--> bounded queue
    +--> 6 monitoring workers
            |
            +--> MonitoringServiceImpl
            +--> AlertServiceImpl
```

### Manual reading workflow

1. The user chooses **Record Vital Reading** and enters a device ID, vital type, and value.
2. `MonitoringServiceImpl` checks that the device exists, is active, and belongs to an active patient.
3. The `VitalReading` entity validates the type and plausible demo range.
4. MySQL stores the reading and commits it.
5. MongoDB receives a document containing event ID, reading ID, patient ID, device ID, vital type, value, timestamp, and source.
6. The latest reading for each vital type is selected and scored.
7. When the configured alert threshold is reached, `AlertServiceImpl` creates an alert unless an Open/Acknowledged alert already exists for that patient.

MySQL commits before the MongoDB mirror. There is no distributed transaction across the two databases. If MongoDB is temporarily unavailable during a write, the application reports a warning and the authoritative SQL record remains saved.

## 6. Database design

### 6.1 MySQL: `VitalWatchDB`

MySQL contains the six relational tables used by the assignment.

| Table | Primary key | Main relationship/purpose |
|---|---|---|
| `Ward` | `WardID` | A ward can contain multiple patients. |
| `Patient` | `PatientID` | `WardID` references `Ward`. Stores first/last name and status. |
| `Device` | `DeviceID` | `PatientID` references `Patient`. Stores type and status. |
| `VitalReading` | `ReadingID` | `DeviceID` references `Device`. Stores type, value, and timestamp. |
| `Alert` | `AlertID` | `PatientID` references `Patient`. Stores severity, trigger time, status, acknowledgement. |
| `CareTeamAssignment` | `AssignmentID` | `PatientID` references `Patient`; stores nurse ID and assignment time. |

Important constraints include foreign keys, status/type checks, unique ward names, and an index on `(DeviceID, RecordedAt)` for reading history retrieval. The `AcknowledgedAt` column is included so alert acknowledgement persists both who acknowledged and when.

The MySQL seed script creates:

- 10 wards
- 20 patients
- 20 monitoring devices
- 200 sample vital readings
- 20 sample alerts
- 20 care-team assignments

The seed uses explicit IDs and `INSERT IGNORE`. The schema and seed are combined in the root-level `VitalWatch.sql` file. It is suitable for first-time Docker volume initialization and does not create duplicate fixed-ID seed rows if run again.

### 6.2 MongoDB: `VitalWatchMongo`

MongoDB contains two event collections:

| Collection | Contents |
|---|---|
| `vital_readings` | One document per reading event. Indexed by unique `EventID` and by `PatientID` plus descending `RecordedAt`. |
| `alerts` | One document per alert. Indexed by unique `AlertID` and by `PatientID` plus descending `TriggeredAt`. |

At startup, the application copies existing MySQL readings and alerts into the corresponding MongoDB collections using stable IDs such as `mysql-reading-<ReadingID>`. New readings use the same deterministic ID based on the generated SQL `ReadingID`. The application uses upserts, which means a repeated startup or retry updates the matching document instead of creating another copy. The legacy embedded `patients` collection from the earlier implementation is not modified.

### 6.3 Connection settings

The package's `.env` is preconfigured with the credentials supplied for this local demo. The application connects using:

- MySQL: `127.0.0.1:3307`, database `VitalWatchDB`, application user `vitalwatch`
- MongoDB: `127.0.0.1:27018`, database `VitalWatchMongo`, authentication database `admin`

MongoDB host port `27018` avoids the native Windows MongoDB process previously found listening on `27017`. MySQL host port `3307` avoids a native MySQL service occupying `3306`.

The Compose file explicitly names the existing project volumes `vitalwatch_vitalwatch_mysql_data` and `vitalwatch_vitalwatch_mongo_data` so this new folder can reuse the previous VitalWatch database volumes. The old containers must be stopped before starting the new Compose file because the container names are fixed. The root-level `VitalWatch.sql` and `VitalWatchMongo.js` files are initialization scripts for a brand-new empty volume; Docker does not replay them against an existing volume.

## 7. Functional menu explanation

| Option | What it does | Main method |
|---:|---|---|
| 1 | Lists wards | `PatientServiceImpl.GetAllWards()` |
| 2 | Validates and registers a patient | `PatientServiceImpl.RegisterPatient()` |
| 3 | Lists patients | `PatientServiceImpl.GetAllPatients()` |
| 4 | Assigns a heart-rate, oxygen, or temperature device | `DeviceServiceImpl.AssignDevice()` |
| 5 | Lists devices | `DeviceServiceImpl.GetAllDevices()` |
| 6 | Saves a manual vital reading and runs EWS/alert logic | `MonitoringServiceImpl.RecordVitalReading()` |
| 7 | Shows latest patient readings and MongoDB copy count | `MonitoringServiceImpl.GetReadingsForPatient()` |
| 8 | Calculates score using latest value per vital type | `MonitoringServiceImpl.CalculateEarlyWarningScore()` |
| 9 | Lists clinical alerts | `AlertServiceImpl.GetAllAlerts()` |
| 10 | Changes alert to Acknowledged and stores nurse/time | `AlertServiceImpl.AcknowledgeAlert()` |
| 11 | Changes alert to Resolved | `AlertServiceImpl.ResolveAlert()` |
| 12 | Adds a nurse assignment | `CareTeamServiceImpl.AssignNurse()` |
| 13 | Shows patient and active-alert counts per ward | Menu analytics function |
| 14 | Runs the 300-patient simulation | `LiveMonitoringDemo.Start()` |
| 15 | Shows connected, disconnected, and no-data devices | `MonitoringServiceImpl.GetDisconnectedDevices()` |
| 16 | Shows MongoDB reading/alert document counts | MongoDB collection counts |
| 0 | Closes connections and exits | `main()` cleanup |

## 8. Early Warning Score (EWS)

The score uses the newest reading of each available vital type. The demo thresholds are configurable in `.env`:

| Vital | 1 point | 2 points |
|---|---|---|
| Heart rate | Below 50 or above 110 | Below 40 or 130 and above |
| SpO2 | Below 94 | Below 90 |
| Temperature | Below 36.0 or above 37.9 | Below 35.0 or 39.0 and above |

Severity bands:

| Total score | Severity |
|---:|---|
| 0-1 | Low |
| 2 | Medium |
| 3-4 | High |
| 5 or more | Critical |

A new alert is created when the score is at least 2. If the patient already has an Open or Acknowledged alert, a duplicate active alert is not created.

This is a custom classroom/demo rule. It is not NEWS2, does not include all clinical observations, and is not approved for clinical decision-making.

## 9. 300-patient live monitoring demonstration

Menu option 14 implements the required concurrency demonstration.

1. It creates or reuses 300 generated `LoadTest### Demo` patients.
2. It ensures each generated patient has one active monitoring device.
3. It resolves old Open/Acknowledged alerts for that generated load-test group only, preserving their history. Ordinary patient alerts are not changed.
4. It starts 300 producer threads. Each producer emits one synthetic reading every 2-3 seconds.
5. A bounded, thread-safe queue buffers the readings.
6. Six worker threads consume the queue. Each worker has its own MySQL and MongoDB connections.
7. Workers store readings, score incoming events, and create the first qualifying alert for each patient in the current run.
8. The program reports readings processed, queue drops, alerts created, average/maximum measured producer-to-alert latency, and whether the observed maximum was within five seconds.

The default scenario is `deteriorating` to make alert generation visible during a short presentation. `normal` generates values in the expected demo band. `mixed` alternates normal and abnormal values. A 15-second run is suggested for a short presentation.

The program measures actual latency on the machine. It does not hard-code a PASS. Docker resource allocation, CPU, disk throughput, and other running applications affect the result. Run the demo on the exact computer used for assessment before making a performance claim.

## 10. Device disconnect detection

For every device, the monitoring query obtains the maximum `RecordedAt` timestamp from its readings:

- `CONNECTED`: active device and latest reading is no older than 300 seconds.
- `DISCONNECTED`: active device and latest reading is older than 300 seconds.
- `NO DATA YET`: no reading exists for that device.
- `INACTIVE` / `MAINTENANCE`: device's stored status is not active.

The disconnect check is observational: it does not change `Device.Status`. This keeps it possible for a device to resume reporting without changing its database status.

## 11. Installation and startup on Windows PowerShell

### Step 1: Stop the old project without deleting data

If the old Python program is running, press `Ctrl+C`. Then open PowerShell in the old folder and run:

```powershell
docker compose down
```

Do not use `docker compose down -v`; the `-v` option deletes database volumes.

### Step 2: Extract and install

Extract `VitalWatch_Project.zip` to a new folder such as:

```text
D:\Downloads\VitalWatch_Project
```

Open PowerShell in that folder:

```powershell
py -m pip install -r requirements.txt
```

### Step 3: Start databases

```powershell
docker compose up -d --wait
docker compose ps
```

Both containers should show `healthy`:

- `vitalwatch-mysql` on `3307 -> 3306`
- `vitalwatch-mongodb` on `27018 -> 27017`

### Step 4: Start the application

```powershell
py MainModule.py
```

Alternatively run:

```powershell
.\Start-VitalWatch.ps1
```

The application checks both connections, initializes MongoDB collections/indexes, copies existing SQL readings/alerts to MongoDB, and then displays the menu.

### Step 5: Stop cleanly

```powershell
.\Stop-VitalWatch.ps1
```

This stops containers but preserves volumes.

## 12. Suggested five-minute demonstration script

1. Start the program and point out that both MySQL and MongoDB connect.
2. Select `1` to show the 10 wards.
3. Select `3` to show the seeded 20 patients.
4. Select `5` to show devices.
5. Select `6`, enter Device ID `3` (the seeded HeartRateMonitor for an active patient), choose HeartRate, and enter `135`. Explain that the educational rule gives the high heart rate two points and triggers an alert.
6. Select `8` for that patient to show the EWS result and missing vital observations.
7. Select `9` to show the alert. Select `10` and enter a nurse ID, then select `9` again to show the acknowledgement. Select `11` to resolve it.
8. Select `16` to show MongoDB event counts. Explain that MySQL retains relational records and MongoDB records the event documents.
9. Select `14`, accept 15 seconds, and use the default `deteriorating` scenario. Explain producers, bounded queue, worker pool, and measured alert latency.
10. Select `15` to demonstrate disconnect checking.

Because the 300-patient demo creates generated patients and readings, its test data remains in the database. It is deliberately named `LoadTest### Demo` so it is easy to distinguish from the 20 ordinary sample patients.

## 13. Test and validation status

The following checks were executed in the package-building environment:

| Check | Result |
|---|---|
| Python syntax compilation (`compileall`) | PASS |
| Import of all 27 application modules | PASS |
| Reading validation tests | PASS |
| Normal EWS test | PASS |
| Critical EWS test | PASS |
| Latest-reading selection test | PASS |
| MongoDB existing-index reuse test | PASS |
| MongoDB incompatible-index safety test | PASS |
| Total unit tests | 8 passed |
| Docker Compose runtime validation | Not run in builder environment; Docker CLI was unavailable |
| MySQL/MongoDB integration against the user's Docker volumes | Not run in builder environment; must be verified on the Windows host |
| 300-patient latency benchmark | Not run in builder environment; must be measured on the assessment computer |

The source and tests pass local static/unit checks. New manual readings use the same deterministic MongoDB event key (`mysql-reading-<ReadingID>`) as startup synchronization, so retries and repeated startup synchronize one document per SQL reading instead of duplicating it. No remote Docker/database result or 5-second performance result is claimed. The first Windows run is the final integration test against your actual Docker services and existing volumes.

## 14. Known boundaries and safe operation

- The interface is terminal-based; there is no browser UI.
- Nurse IDs are entered manually. No nurse login/authentication workflow is included.
- MySQL is the relational source of truth. MongoDB contains event/audit copies, not a second independent patient registry.
- The two databases do not share a distributed transaction. If MongoDB copying fails after a successful MySQL commit, a warning is printed and MySQL remains authoritative.
- The seed scripts run automatically only when Docker initializes a new empty data volume. Existing named volumes keep their current data and do not replay initialization scripts.
- The Compose file reuses existing VitalWatch volume names. Stop old containers first to avoid a fixed container-name conflict.
- `.env` contains the local credentials supplied for this demo and is ignored by Git. Never commit or distribute it outside the intended local assessment machine. Change all credentials before any non-local deployment.
- The score thresholds and readings are not medical guidance. No real patient data should be entered.

## 15. Viva explanation

**What is VitalWatch?**  A Python terminal application that demonstrates remote collection of vital readings, simple risk scoring, alert generation, and monitoring of device connectivity.

**Why use two databases?**  MySQL stores related entities with primary and foreign keys. MongoDB stores reading and alert events as documents for an event-oriented audit view.

**What does DAO mean in this project?**  The `dao/` package contains each service interface and its implementation. The interface states the available operations; the implementation performs the database work.

**What is an entity?**  A Python class representing a business record such as a Patient, Device, or Alert. It does not open database connections.

**Why use a queue?**  Producers and database workers run separately. The queue absorbs short bursts and prevents every simulated device from writing directly to the database at the same instant.

**Why is the queue bounded?**  It places a memory limit on queued events. If it fills, the simulation counts dropped events instead of growing memory without limit.

**Why use multiple workers?**  Multiple consumers process queued readings concurrently. The demo records producer-to-alert latency using a monotonic clock so queue wait, database work, and alert persistence are included in the measurement.

**What is disconnect detection?**  It compares the current time with each device's latest reading. If an active device has not reported for more than five minutes, it is classified as disconnected.

**Is the EWS medically valid?**  No. It is a configurable classroom demonstration rule and is explicitly labelled not clinically validated.

**What is tested?**  Entity reading validation and pure EWS calculation behavior have automated unit tests. Database integration and performance need to be run on the assessment computer.
