from datetime import datetime, time, timezone

from exception import InputValidationException
from util.MongoConnUtil import MongoConnUtil
from util.PropertyUtil import PropertyUtil


class MongoActivityLogService:

    def __init__(self, Properties=None):
        self.Properties = Properties or PropertyUtil()
        self._IndexesReady = False

    @property
    def Collection(self):
        Settings = self.Properties.GetMongoSettings()
        Database = MongoConnUtil.GetDatabase(self.Properties)
        Collection = Database[Settings["collection"]]
        if not self._IndexesReady:
            Collection.create_index("record_id")
            Collection.create_index("timestamp")
            Collection.create_index("operation")
            self._IndexesReady = True
        return Collection

    def LogOperation(self, Operation, RecordID, PerformedBy, Details):
        Document = {
            "operation": str(Operation),
            "record_id": RecordID,
            "performed_by": str(
                PerformedBy or self.Properties.GetActor()
            ),
            "timestamp": datetime.now(timezone.utc),
            "details": Details or {},
        }
        Result = self.Collection.insert_one(Document)
        Document["_id"] = Result.inserted_id
        return Document

    def FindByRecordID(self, RecordID, Limit=100):
        Cursor = self.Collection.find({"record_id": RecordID})
        return list(Cursor.sort("timestamp", -1).limit(Limit))

    def FindByDateRange(self, StartDate, EndDate, Limit=500):
        if StartDate > EndDate:
            raise InputValidationException(
                "Start date cannot be after end date."
            )
        Start = datetime.combine(
            StartDate, time.min, tzinfo=timezone.utc
        )
        End = datetime.combine(
            EndDate, time.max, tzinfo=timezone.utc
        )
        Query = {"timestamp": {"$gte": Start, "$lte": End}}
        Cursor = self.Collection.find(Query)
        return list(Cursor.sort("timestamp", -1).limit(Limit))

    def CountByOperation(self):
        Pipeline = [
            {"$group": {"_id": "$operation", "count": {"$sum": 1}}},
            {"$sort": {"count": -1, "_id": 1}},
        ]
        return list(self.Collection.aggregate(Pipeline))

    def GetRecentLogs(self, Limit=50):
        Cursor = self.Collection.find({})
        return list(Cursor.sort("timestamp", -1).limit(Limit))
