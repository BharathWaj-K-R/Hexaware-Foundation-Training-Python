import queue
import random
import threading
import time
from datetime import datetime

from dao.AlertServiceImpl import AlertServiceImpl
from dao.MonitoringServiceImpl import MonitoringServiceImpl, CalculateEWSFromReadings
from entity.VitalReading import VitalReading
from util.PropertyUtil import PropertyUtil


class LiveMonitoringDemo:
    """Small producer/queue/worker simulation for the required 300-patient demo."""

    def __init__(self, PatientService, DeviceService, AlertService,
                 DurationSeconds=15, Scenario="deteriorating"):
        self.PatientService = PatientService
        self.DeviceService = DeviceService
        self.AlertService = AlertService
        self.DurationSeconds = max(5, int(DurationSeconds))
        self.Scenario = Scenario.lower()
        self.Config = PropertyUtil.GetSimulationConfig()
        self.PatientCount = self.Config["patients"]
        self.WorkerCount = self.Config["workers"]
        self.WorkQueue = queue.Queue(maxsize=self.Config["queue_size"])
        self.ProducerDone = threading.Event()
        self.StopProducers = threading.Event()
        self.Lock = threading.Lock()
        self.AlertedPatients = set()
        self.Metrics = {
            "processed": 0,
            "dropped": 0,
            "alerts_created": 0,
            "alert_latencies": [],
            "errors": [],
        }

    def _produce_for_patient(self, PatientID, DeviceID, EndTime):
        vital_types = ("HeartRate", "SpO2", "Temperature")
        sequence = 0
        while time.monotonic() < EndTime and not self.StopProducers.is_set():
            vital_type = vital_types[sequence % len(vital_types)]
            if self.Scenario == "normal":
                values = {"HeartRate": random.uniform(72, 88),
                          "SpO2": random.uniform(95, 99),
                          "Temperature": random.uniform(36.4, 37.4)}
            elif self.Scenario == "mixed":
                values = {"HeartRate": random.choice([82, 88, 118, 135]),
                          "SpO2": random.choice([97, 96, 93, 88]),
                          "Temperature": random.choice([37.0, 37.4, 38.2, 39.2])}
            else:
                values = {"HeartRate": 135, "SpO2": 88, "Temperature": 39.2}

            recorded_at = datetime.now().replace(microsecond=0)
            item = {
                "patient_id": PatientID,
                "device_id": DeviceID,
                "vital_type": vital_type,
                "value": round(values[vital_type], 1),
                "recorded_at": recorded_at,
                "enqueued_at": time.monotonic(),
            }
            try:
                self.WorkQueue.put(item, timeout=1)
            except queue.Full:
                with self.Lock:
                    self.Metrics["dropped"] += 1
            sequence += 1
            time.sleep(random.uniform(2.0, 3.0))

    def _worker(self, WorkerNumber, monitor, alerts):
        try:
            while True:
                if self.ProducerDone.is_set() and self.WorkQueue.empty():
                    break
                try:
                    item = self.WorkQueue.get(timeout=0.3)
                except queue.Empty:
                    continue
                try:
                    reading = VitalReading(
                        None, item["device_id"], item["vital_type"], item["value"],
                        item["recorded_at"], item["patient_id"], "SIMULATION",
                    )
                    monitor.RecordVitalReading(reading)
                    # The live queue evaluates the incoming event immediately. The
                    # regular menu's EWS option aggregates the latest values by type.
                    score = CalculateEWSFromReadings([reading])
                    should_create_alert = False
                    if score["score"] >= PropertyUtil.GetEWSConfig()["alert_threshold_score"]:
                        with self.Lock:
                            if item["patient_id"] not in self.AlertedPatients:
                                self.AlertedPatients.add(item["patient_id"])
                                should_create_alert = True
                    try:
                        alert = (
                            alerts.CreateAlertIfRequired(item["patient_id"], score)
                            if should_create_alert else None
                        )
                    except Exception:
                        if should_create_alert:
                            with self.Lock:
                                self.AlertedPatients.discard(item["patient_id"])
                        raise
                    with self.Lock:
                        self.Metrics["processed"] += 1
                        if alert and alerts.LastAlertCreated:
                            self.Metrics["alerts_created"] += 1
                            # Measure end-to-end latency from producer enqueue to alert
                            # persistence using a monotonic clock (not rounded wall time).
                            latency = max(0.0, time.monotonic() - item["enqueued_at"])
                            self.Metrics["alert_latencies"].append(latency)
                except Exception as exc:
                    with self.Lock:
                        if len(self.Metrics["errors"]) < 10:
                            self.Metrics["errors"].append(f"Worker {WorkerNumber}: {exc}")
                finally:
                    self.WorkQueue.task_done()
        finally:
            monitor.Close()
            alerts.Close()

    def Start(self):
        print("\n========== LIVE MONITORING DEMONSTRATION ==========")
        print(f"Preparing {self.PatientCount} demo patients and devices...")
        patient_ids = self.PatientService.EnsureLoadTestPatients(self.PatientCount)
        patient_device_pairs = self.DeviceService.EnsureDevicesForPatients(patient_ids)
        self.AlertService.ResolveOpenAlertsForPatients(patient_ids)

        # Open worker connections before producers start. This prevents queued work
        # from being stranded if a database connection cannot be created.
        worker_services = []
        try:
            for _ in range(self.WorkerCount):
                monitor = MonitoringServiceImpl()
                try:
                    alerts = AlertServiceImpl()
                except Exception:
                    monitor.Close()
                    raise
                worker_services.append((monitor, alerts))
        except Exception:
            for monitor, alerts in worker_services:
                monitor.Close()
                alerts.Close()
            raise

        workers = []
        for worker_number, (monitor, alerts) in enumerate(worker_services, start=1):
            thread = threading.Thread(
                target=self._worker,
                args=(worker_number, monitor, alerts),
                daemon=True,
            )
            workers.append(thread)
            thread.start()

        end_time = time.monotonic() + self.DurationSeconds
        producers = []
        for patient_id, device_id in patient_device_pairs:
            thread = threading.Thread(
                target=self._produce_for_patient,
                args=(patient_id, device_id, end_time),
                daemon=True,
            )
            producers.append(thread)
            thread.start()

        print(f"Patients: {len(patient_device_pairs)} | Workers: {self.WorkerCount} | Duration: {self.DurationSeconds}s")
        print("Reading interval: 2-3 seconds per simulated patient")
        print("Scenario:", self.Scenario)
        print("Press Ctrl+C to stop the demonstration early.\n")

        try:
            for producer in producers:
                producer.join()
        except KeyboardInterrupt:
            print("\nStop requested. Stopping producers and draining the queue...")
            self.StopProducers.set()
            for producer in producers:
                producer.join()
        finally:
            self.ProducerDone.set()
            self.WorkQueue.join()
            for worker in workers:
                worker.join(timeout=10)

        latencies = self.Metrics["alert_latencies"]
        print("\n========== SIMULATION RESULTS ==========")
        print("Patients simulated:", len(patient_device_pairs))
        print("Vital readings processed:", self.Metrics["processed"])
        print("Queue-full readings dropped:", self.Metrics["dropped"])
        print("New alerts created:", self.Metrics["alerts_created"])
        print("Configured alert latency target: <= 5 seconds")
        if latencies:
            max_latency = max(latencies)
            average_latency = sum(latencies) / len(latencies)
            print(f"Average alert latency: {average_latency:.3f} seconds")
            print(f"Maximum alert latency: {max_latency:.3f} seconds")
            print("Latency target:", "PASS" if max_latency <= 5 else "NOT MET")
        else:
            print("Alert latency: no new alerts were generated during this run.")
        if self.Metrics["errors"]:
            print("Worker errors (first 10):")
            for error in self.Metrics["errors"]:
                print(" -", error)
        print("Note: observed performance depends on the computer and Docker resources.")
        return self.Metrics
