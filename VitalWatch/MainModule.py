import sys

from dao.AlertServiceImpl import AlertServiceImpl
from dao.CareTeamServiceImpl import CareTeamServiceImpl
from dao.DeviceServiceImpl import DeviceServiceImpl
from dao.MonitoringServiceImpl import MonitoringServiceImpl
from dao.PatientServiceImpl import PatientServiceImpl
from entity.Device import Device
from entity.Patient import Patient
from entity.VitalReading import VitalReading
from exception.DatabaseConnectionException import DatabaseConnectionException
from simulation.LiveMonitoringDemo import LiveMonitoringDemo
from util.PropertyUtil import PropertyUtil


def ReadInteger(Prompt):
    value = input(Prompt).strip()
    return int(value)


def PrintWards(PatientService):
    print("\n========== WARDS ==========")
    for ward in PatientService.GetAllWards():
        print(ward)


def PrintPatients(PatientService):
    print("\n========== PATIENTS ==========")
    patients = PatientService.GetAllPatients()
    if not patients:
        print("No patients found.")
        return
    for patient in patients:
        print(patient)
    print("Total patients:", len(patients))


def RegisterPatient(PatientService):
    print("\n========== REGISTER PATIENT ==========")
    PrintWards(PatientService)
    first_name = input("First name: ").strip()
    last_name = input("Last name: ").strip()
    ward_id = ReadInteger("Ward ID: ")
    patient = Patient(None, first_name, last_name, ward_id, "Active")
    PatientService.RegisterPatient(patient)


def AssignDevice(DeviceService):
    print("\n========== ASSIGN MONITORING DEVICE ==========")
    patient_id = ReadInteger("Patient ID: ")
    print("1. Heart Rate Monitor")
    print("2. Pulse Oximeter")
    print("3. Temperature Sensor")
    choice = ReadInteger("Device type: ")
    device_types = {1: "HeartRateMonitor", 2: "PulseOximeter", 3: "TemperatureSensor"}
    if choice not in device_types:
        raise ValueError("Select device type 1, 2 or 3.")
    DeviceService.AssignDevice(Device(None, patient_id, device_types[choice], "Active"))


def RecordReading(MonitoringService, AlertService):
    print("\n========== RECORD VITAL READING ==========")
    device_id = ReadInteger("Device ID: ")
    print("1. HeartRate (bpm)")
    print("2. SpO2 (percent)")
    print("3. Temperature (Celsius)")
    choice = ReadInteger("Vital type: ")
    vital_types = {1: "HeartRate", 2: "SpO2", 3: "Temperature"}
    if choice not in vital_types:
        raise ValueError("Select vital type 1, 2 or 3.")
    value = float(input("Reading value: "))
    reading = VitalReading(None, device_id, vital_types[choice], value)
    result = MonitoringService.RecordVitalReading(reading)
    print("Saved to MySQL:", result["reading"])
    print("MongoDB event copy:", "saved" if result["mongo_saved"] else "not saved")

    score = MonitoringService.CalculateEarlyWarningScore(result["reading"].PatientID)
    print(f"Early Warning Score: {score['score']} ({score['severity']})")
    alert = AlertService.CreateAlertIfRequired(result["reading"].PatientID, score)
    if alert and AlertService.LastAlertCreated:
        print("Clinical alert created:", alert)
    elif alert:
        print("An active alert already exists for this patient:", alert.AlertID)
    else:
        print("No alert threshold reached.")


def ViewPatientHistory(MonitoringService):
    patient_id = ReadInteger("Patient ID: ")
    readings = MonitoringService.GetReadingsForPatient(patient_id, 30)
    print(f"\n========== VITAL HISTORY: PATIENT {patient_id} ==========")
    if not readings:
        print("No vital readings found.")
        return
    for reading in readings:
        print(reading)
    print("MongoDB event documents:", MonitoringService.GetMongoReadingCount(patient_id))


def CalculateScore(MonitoringService, AlertService):
    patient_id = ReadInteger("Patient ID: ")
    result = MonitoringService.CalculateEarlyWarningScore(patient_id)
    print("\n========== EARLY WARNING SCORE ==========")
    print("Patient ID:", patient_id)
    print("Score:", result["score"])
    print("Severity:", result["severity"])
    for vital_type, detail in result["details"].items():
        print(f"{vital_type}: {detail['value']} | Points: {detail['points']}")
    if result["missing_vitals"]:
        print("Missing readings:", ", ".join(result["missing_vitals"]))
    print(result["notice"])
    alert = AlertService.CreateAlertIfRequired(patient_id, result)
    if alert and AlertService.LastAlertCreated:
        print("Alert created:", alert)
    elif alert:
        print("Active alert already exists:", alert.AlertID)
    else:
        print("No alert threshold reached.")


def ViewAlerts(AlertService):
    rows = AlertService.GetAllAlerts()
    print("\n========== CLINICAL ALERTS ==========")
    if not rows:
        print("No alerts found.")
        return
    for row in rows:
        print(
            f"Alert ID: {row[0]} | Patient: {row[7]} {row[8]} ({row[1]}) | "
            f"Severity: {row[2]} | Status: {row[4]} | Triggered: {row[3]} | "
            f"Acknowledged By: {row[5] or '-'}"
        )


def ViewWardAnalytics(PatientService, AlertService):
    patients = PatientService.GetAllPatients()
    wards = PatientService.GetAllWards()
    alerts = AlertService.GetAllAlerts()
    print("\n========== WARD ANALYTICS ==========")
    for ward in wards:
        ward_patients = [patient for patient in patients if patient.WardID == ward.WardID]
        open_patient_ids = {
            row[1] for row in alerts if row[4] in ("Open", "Acknowledged")
        }
        risk_count = sum(1 for patient in ward_patients if patient.PatientID in open_patient_ids)
        print(
            f"{ward.WardName:<20} | Patients: {len(ward_patients):<4} "
            f"| Active alerts: {risk_count}"
        )
    print("Total registered patients:", len(patients))
    print("Total alerts:", len(alerts))


def ViewMongoAudit(MonitoringService, AlertService):
    readings = MonitoringService.mongo_readings.count_documents({})
    alerts = AlertService.mongo_alerts.count_documents({})
    print("\n========== MONGODB AUDIT STORE ==========")
    print("Vital reading event documents:", readings)
    print("Alert event documents:", alerts)
    print("MySQL remains the authoritative relational record.")


def ShowMenu():
    print("\n========== VITALWATCH SYSTEM ==========")
    print("REMOTE PATIENT MONITORING PLATFORM")
    print("1.  View Wards")
    print("2.  Register Patient")
    print("3.  View Patients")
    print("4.  Assign Monitoring Device")
    print("5.  View Devices")
    print("6.  Record Vital Reading")
    print("7.  View Patient Vital History")
    print("8.  Calculate Early Warning Score")
    print("9.  View Clinical Alerts")
    print("10. Acknowledge Alert")
    print("11. Resolve Alert")
    print("12. Assign Nurse to Patient")
    print("13. View Ward Analytics")
    print("14. Start 300-Patient Live Monitoring Demo")
    print("15. Run Device Disconnect Check")
    print("16. View MongoDB Audit Counts")
    print("0.  Exit")


def CloseServices(Services):
    for service in Services:
        try:
            service.Close()
        except Exception:
            pass


def main():
    services = []
    try:
        print("Starting VitalWatch...")
        patient_service = PatientServiceImpl()
        services.append(patient_service)
        device_service = DeviceServiceImpl()
        services.append(device_service)
        monitoring_service = MonitoringServiceImpl()
        services.append(monitoring_service)
        alert_service = AlertServiceImpl()
        services.append(alert_service)
        care_team_service = CareTeamServiceImpl()
        services.append(care_team_service)

        # Synchronize seeded SQL records into MongoDB using stable IDs; safe to repeat.
        reading_count = monitoring_service.SyncExistingReadingsToMongo()
        alert_count = alert_service.SyncExistingAlertsToMongo()
        mysql = PropertyUtil.GetMySQLConfig()
        mongo = PropertyUtil.GetMongoConfig()
        print("\nVITALWATCH SYSTEM READY")
        print(f"MySQL connected: {mysql['host']}:{mysql['port']} / {mysql['database']}")
        print(f"MongoDB connected: {mongo['uri'].split('@')[-1]} / {mongo['database']}")
        print(f"MongoDB synchronized: {reading_count} reading records, {alert_count} alerts")
        print("Educational simulation only. Not for clinical decisions.")

        while True:
            ShowMenu()
            try:
                choice = input("Enter your choice: ").strip()
                if choice == "0":
                    print("Exiting VitalWatch. Goodbye.")
                    break
                elif choice == "1":
                    PrintWards(patient_service)
                elif choice == "2":
                    RegisterPatient(patient_service)
                elif choice == "3":
                    PrintPatients(patient_service)
                elif choice == "4":
                    AssignDevice(device_service)
                elif choice == "5":
                    print("\n========== MONITORING DEVICES ==========")
                    devices = device_service.GetAllDevices()
                    for device in devices:
                        print(device)
                    print("Total devices:", len(devices))
                elif choice == "6":
                    RecordReading(monitoring_service, alert_service)
                elif choice == "7":
                    ViewPatientHistory(monitoring_service)
                elif choice == "8":
                    CalculateScore(monitoring_service, alert_service)
                elif choice == "9":
                    ViewAlerts(alert_service)
                elif choice == "10":
                    alert_id = ReadInteger("Alert ID: ")
                    nurse_id = ReadInteger("Nurse ID: ")
                    print("Alert acknowledged:", alert_service.AcknowledgeAlert(alert_id, nurse_id))
                elif choice == "11":
                    alert_id = ReadInteger("Alert ID: ")
                    print("Alert resolved:", alert_service.ResolveAlert(alert_id))
                elif choice == "12":
                    patient_id = ReadInteger("Patient ID: ")
                    nurse_id = ReadInteger("Nurse ID: ")
                    assignment_id = care_team_service.AssignNurse(patient_id, nurse_id)
                    print("Nurse assigned successfully. Assignment ID:", assignment_id)
                elif choice == "13":
                    ViewWardAnalytics(patient_service, alert_service)
                elif choice == "14":
                    duration = input("Demo duration in seconds [15]: ").strip()
                    duration = int(duration) if duration else 15
                    scenario = input("Scenario [deteriorating/normal/mixed] (default deteriorating): ").strip().lower()
                    scenario = scenario or "deteriorating"
                    if scenario not in ("deteriorating", "normal", "mixed"):
                        raise ValueError("Scenario must be deteriorating, normal or mixed.")
                    demo = LiveMonitoringDemo(
                        patient_service, device_service, alert_service,
                        DurationSeconds=duration, Scenario=scenario,
                    )
                    demo.Start()
                elif choice == "15":
                    disconnected = monitoring_service.GetDisconnectedDevices(
                        PropertyUtil.GetSimulationConfig()["disconnect_timeout_seconds"]
                    )
                    print("\n========== DEVICE CONNECTIVITY ==========")
                    for item in disconnected:
                        print(
                            f"Device {item['device_id']} | Patient {item['patient_id']} | "
                            f"{item['device_type']} | {item['connection_status']} | "
                            f"Last reading: {item['last_reading'] or 'Never'}"
                        )
                    print("Disconnect timeout: 5 minutes")
                elif choice == "16":
                    ViewMongoAudit(monitoring_service, alert_service)
                else:
                    print("Invalid menu choice. Enter a number from 0 to 16.")
            except (ValueError, TypeError) as exc:
                print("Input error:", exc)
            except Exception as exc:
                print("Operation failed:", exc)
    except DatabaseConnectionException as exc:
        print("\nDatabase startup error:", exc)
        print("Check .env, then run: docker compose up -d --wait")
        return 1
    except Exception as exc:
        print("\nVitalWatch could not start:", exc)
        return 1
    finally:
        CloseServices(services)
    return 0


if __name__ == "__main__":
    sys.exit(main())
