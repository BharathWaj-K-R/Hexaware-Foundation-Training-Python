import unittest
from datetime import datetime, timedelta

from dao.MonitoringServiceImpl import CalculateEWSFromReadings
from entity.VitalReading import VitalReading
from exception.DatabaseConnectionException import DatabaseConnectionException
from util.MongoDBConnUtil import MongoDBConnUtil


class TestVitalReading(unittest.TestCase):
    def test_valid_heart_rate(self):
        reading = VitalReading(None, 1, "HeartRate", 82)
        reading.Validate()
        self.assertEqual(reading.VitalType, "HeartRate")

    def test_invalid_spo2(self):
        reading = VitalReading(None, 1, "SpO2", 120)
        with self.assertRaises(ValueError):
            reading.Validate()

    def test_unknown_vital_type(self):
        reading = VitalReading(None, 1, "BloodPressure", 120)
        with self.assertRaises(ValueError):
            reading.Validate()


class TestEarlyWarningScore(unittest.TestCase):
    def test_normal_values_produce_low_score(self):
        now = datetime.now()
        readings = [
            VitalReading(1, 1, "HeartRate", 82, now),
            VitalReading(2, 1, "SpO2", 97, now),
            VitalReading(3, 1, "Temperature", 37.0, now),
        ]
        result = CalculateEWSFromReadings(readings)
        self.assertEqual(result["score"], 0)
        self.assertEqual(result["severity"], "Low")
        self.assertEqual(result["missing_vitals"], [])

    def test_deteriorating_values_produce_critical_score(self):
        now = datetime.now()
        readings = [
            VitalReading(1, 1, "HeartRate", 135, now),
            VitalReading(2, 1, "SpO2", 88, now),
            VitalReading(3, 1, "Temperature", 39.2, now),
        ]
        result = CalculateEWSFromReadings(readings)
        self.assertEqual(result["score"], 6)
        self.assertEqual(result["severity"], "Critical")

    def test_latest_measurement_is_selected_per_type(self):
        now = datetime.now()
        readings = [
            VitalReading(1, 1, "HeartRate", 135, now - timedelta(minutes=1)),
            VitalReading(2, 1, "HeartRate", 80, now),
        ]
        result = CalculateEWSFromReadings(readings)
        self.assertEqual(result["score"], 0)
        self.assertEqual(result["details"]["HeartRate"]["value"], 80)
        self.assertIn("SpO2", result["missing_vitals"])


class FakeMongoCollection:
    def __init__(self, indexes=None):
        self.indexes = indexes or []
        self.created = []

    def list_indexes(self):
        return iter(self.indexes)

    def create_index(self, keys, unique=False, name=None):
        self.created.append((list(keys), unique, name))
        return name


class TestMongoIndexSetup(unittest.TestCase):
    def test_reuses_equivalent_existing_index_with_different_name(self):
        collection = FakeMongoCollection([
            {"name": "UX_PatientID", "key": {"PatientID": 1}, "unique": True}
        ])
        index_name = MongoDBConnUtil._ensure_index(
            collection, [("PatientID", 1)], Unique=True, Name="PatientID_1"
        )
        self.assertEqual(index_name, "UX_PatientID")
        self.assertEqual(collection.created, [])

    def test_rejects_existing_index_with_wrong_uniqueness(self):
        collection = FakeMongoCollection([
            {"name": "PatientID_1", "key": {"PatientID": 1}, "unique": False}
        ])
        with self.assertRaises(DatabaseConnectionException):
            MongoDBConnUtil._ensure_index(
                collection, [("PatientID", 1)], Unique=True, Name="UX_PatientID"
            )

if __name__ == "__main__":
    unittest.main(verbosity=2)
