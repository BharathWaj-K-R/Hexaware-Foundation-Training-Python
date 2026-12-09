const target = db.getSiblingDB("VitalWatchMongo");

if (!target.getCollectionNames().includes("vital_readings")) {
    target.createCollection("vital_readings");
}
if (!target.getCollectionNames().includes("alerts")) {
    target.createCollection("alerts");
}

target.vital_readings.createIndex(
    { EventID: 1 },
    { unique: true, name: "UX_VitalEventID" }
);
target.vital_readings.createIndex(
    { PatientID: 1, RecordedAt: -1 },
    { name: "IX_VitalPatientTime" }
);
target.alerts.createIndex(
    { AlertID: 1 },
    { unique: true, name: "UX_AlertID" }
);
target.alerts.createIndex(
    { PatientID: 1, TriggeredAt: -1 },
    { name: "IX_AlertPatientTime" }
);

print("VitalWatchMongo collections and indexes are ready.");
