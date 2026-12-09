from util.PropertyUtil import PropertyUtil
from exception.DatabaseConnectionException import DatabaseConnectionException


class MongoDBConnUtil:
    @staticmethod
    def GetClient():
        config = PropertyUtil.GetMongoConfig()
        try:
            from pymongo import MongoClient
            client = MongoClient(
                config["uri"],
                serverSelectionTimeoutMS=config["server_selection_timeout_ms"],
            )
            client.admin.command("ping")
            return client
        except ImportError as exc:
            raise DatabaseConnectionException(
                "pymongo is not installed. Run: py -m pip install -r requirements.txt"
            ) from exc
        except Exception as exc:
            raise DatabaseConnectionException(f"MongoDB connection failed: {exc}") from exc

    @staticmethod
    def GetDatabase(Client=None):
        config = PropertyUtil.GetMongoConfig()
        client = Client or MongoDBConnUtil.GetClient()
        return client[config["database"]]

    @staticmethod
    def _ensure_index(Collection, Keys, Unique=False, Name=None):
        """Reuse an equivalent existing index instead of creating a second name for it."""
        expected_keys = list(Keys)
        for index in Collection.list_indexes():
            existing_keys = list(index.get("key", {}).items())
            if existing_keys == expected_keys:
                if bool(index.get("unique", False)) == bool(Unique):
                    return index.get("name")
                raise DatabaseConnectionException(
                    f"MongoDB index {index.get('name')} exists for {expected_keys} "
                    "but its uniqueness setting does not match the application."
                )
        return Collection.create_index(Keys, unique=Unique, name=Name)

    @staticmethod
    def EnsureCollections(Database):
        existing_collections = Database.list_collection_names()
        if "vital_readings" not in existing_collections:
            Database.create_collection("vital_readings")
        if "alerts" not in existing_collections:
            Database.create_collection("alerts")
        readings = Database["vital_readings"]
        alerts = Database["alerts"]
        MongoDBConnUtil._ensure_index(
            readings, [("EventID", 1)], Unique=True, Name="UX_VitalEventID"
        )
        MongoDBConnUtil._ensure_index(
            readings, [("PatientID", 1), ("RecordedAt", -1)], Name="IX_VitalPatientTime"
        )
        MongoDBConnUtil._ensure_index(
            alerts, [("AlertID", 1)], Unique=True, Name="UX_AlertID"
        )
        MongoDBConnUtil._ensure_index(
            alerts, [("PatientID", 1), ("TriggeredAt", -1)], Name="IX_AlertPatientTime"
        )
