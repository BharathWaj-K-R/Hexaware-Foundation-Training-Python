CREATE DATABASE IF NOT EXISTS VitalWatchDB CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE VitalWatchDB;

CREATE TABLE IF NOT EXISTS Ward (
    WardID INT AUTO_INCREMENT PRIMARY KEY,
    WardName VARCHAR(100) NOT NULL UNIQUE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS Patient (
    PatientID INT AUTO_INCREMENT PRIMARY KEY,
    FirstName VARCHAR(80) NOT NULL,
    LastName VARCHAR(80) NOT NULL,
    WardID INT NOT NULL,
    Status VARCHAR(20) NOT NULL DEFAULT 'Active',
    CONSTRAINT FK_Patient_Ward FOREIGN KEY (WardID) REFERENCES Ward(WardID)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT CK_Patient_Status CHECK (Status IN ('Active', 'Discharged', 'UnderReview')),
    INDEX IX_Patient_WardID (WardID)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS Device (
    DeviceID INT AUTO_INCREMENT PRIMARY KEY,
    PatientID INT NOT NULL,
    DeviceType VARCHAR(50) NOT NULL,
    Status VARCHAR(20) NOT NULL DEFAULT 'Active',
    CONSTRAINT FK_Device_Patient FOREIGN KEY (PatientID) REFERENCES Patient(PatientID)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT CK_Device_Status CHECK (Status IN ('Active', 'Inactive', 'Maintenance')),
    CONSTRAINT CK_Device_Type CHECK (DeviceType IN ('HeartRateMonitor', 'PulseOximeter', 'TemperatureSensor')),
    INDEX IX_Device_PatientID (PatientID)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS VitalReading (
    ReadingID BIGINT AUTO_INCREMENT PRIMARY KEY,
    DeviceID INT NOT NULL,
    VitalType VARCHAR(40) NOT NULL,
    ReadingValue DECIMAL(10,2) NOT NULL,
    RecordedAt DATETIME NOT NULL,
    CONSTRAINT FK_VitalReading_Device FOREIGN KEY (DeviceID) REFERENCES Device(DeviceID)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT CK_VitalReading_Type CHECK (VitalType IN ('HeartRate', 'SpO2', 'Temperature')),
    INDEX IX_VitalReading_DeviceID_RecordedAt (DeviceID, RecordedAt)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS Alert (
    AlertID INT AUTO_INCREMENT PRIMARY KEY,
    PatientID INT NOT NULL,
    Severity VARCHAR(20) NOT NULL,
    TriggeredAt DATETIME NOT NULL,
    Status VARCHAR(20) NOT NULL DEFAULT 'Open',
    AcknowledgedBy VARCHAR(100) NULL,
    AcknowledgedAt DATETIME NULL,
    CONSTRAINT FK_Alert_Patient FOREIGN KEY (PatientID) REFERENCES Patient(PatientID)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    CONSTRAINT CK_Alert_Severity CHECK (Severity IN ('Low', 'Medium', 'High', 'Critical')),
    CONSTRAINT CK_Alert_Status CHECK (Status IN ('Open', 'Acknowledged', 'Resolved')),
    INDEX IX_Alert_PatientID_TriggeredAt (PatientID, TriggeredAt)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS CareTeamAssignment (
    AssignmentID INT AUTO_INCREMENT PRIMARY KEY,
    PatientID INT NOT NULL,
    NurseID INT NOT NULL,
    AssignedFrom DATETIME NOT NULL,
    CONSTRAINT FK_CareTeamAssignment_Patient FOREIGN KEY (PatientID) REFERENCES Patient(PatientID)
        ON UPDATE RESTRICT ON DELETE RESTRICT,
    INDEX IX_CareTeamAssignment_PatientID (PatientID),
    INDEX IX_CareTeamAssignment_NurseID (NurseID)
) ENGINE=InnoDB;


-- ============================================================================
-- DEMO SEED DATA
-- ============================================================================

USE VitalWatchDB;
START TRANSACTION;

INSERT IGNORE INTO Ward (WardID, WardName) VALUES
(1,'ICU'),(2,'Emergency'),(3,'Cardiology'),(4,'Neurology'),(5,'General Medicine'),
(6,'Surgical'),(7,'Paediatrics'),(8,'Orthopaedics'),(9,'Respiratory'),(10,'Post-Operative');

INSERT IGNORE INTO Patient (PatientID, FirstName, LastName, WardID, Status) VALUES
(1,'Aarav','Kumar',1,'Active'),(2,'Diya','Raman',2,'Active'),(3,'Ishaan','Mohan',3,'Active'),
(4,'Ananya','Raj',4,'Active'),(5,'Vihaan','Das',5,'Active'),(6,'Meera','Nair',6,'Active'),
(7,'Arjun','Menon',7,'Active'),(8,'Saanvi','Iyer',8,'Active'),(9,'Kabir','Shah',9,'Active'),
(10,'Aadhya','Rao',10,'Active'),(11,'Reyansh','Singh',1,'Active'),(12,'Myra','Patel',2,'Active'),
(13,'Advait','Joshi',3,'UnderReview'),(14,'Kiara','Kapoor',4,'Active'),(15,'Rohan','Gupta',5,'Active'),
(16,'Ira','Thomas',6,'Active'),(17,'Dev','Pillai',7,'Active'),(18,'Tara','Bose',8,'Active'),
(19,'Neil','Fernandes',9,'Active'),(20,'Zoya','Khan',10,'Active');

INSERT IGNORE INTO Device (DeviceID, PatientID, DeviceType, Status) VALUES
(1,1,'HeartRateMonitor','Active'),(2,2,'PulseOximeter','Active'),(3,3,'HeartRateMonitor','Active'),
(4,4,'PulseOximeter','Active'),(5,5,'HeartRateMonitor','Active'),(6,6,'PulseOximeter','Active'),
(7,7,'HeartRateMonitor','Active'),(8,8,'PulseOximeter','Active'),(9,9,'HeartRateMonitor','Active'),
(10,10,'PulseOximeter','Active'),(11,11,'HeartRateMonitor','Active'),(12,12,'PulseOximeter','Active'),
(13,13,'HeartRateMonitor','Active'),(14,14,'PulseOximeter','Active'),(15,15,'HeartRateMonitor','Active'),
(16,16,'PulseOximeter','Active'),(17,17,'HeartRateMonitor','Active'),(18,18,'PulseOximeter','Active'),
(19,19,'HeartRateMonitor','Active'),(20,20,'PulseOximeter','Active');

INSERT IGNORE INTO VitalReading (ReadingID, DeviceID, VitalType, ReadingValue, RecordedAt)
WITH RECURSIVE seq(n) AS (
    SELECT 1 UNION ALL SELECT n + 1 FROM seq WHERE n < 200
)
SELECT n,
       ((n - 1) DIV 10) + 1,
       CASE WHEN (((n - 1) DIV 10) + 1) % 2 = 1 THEN 'HeartRate' ELSE 'SpO2' END,
       CASE WHEN (((n - 1) DIV 10) + 1) % 2 = 1 THEN 78 + (n % 13) ELSE 95 + (n % 5) END,
       DATE_SUB(NOW(), INTERVAL (200 - n) MINUTE)
FROM seq;

INSERT IGNORE INTO Alert (AlertID, PatientID, Severity, TriggeredAt, Status, AcknowledgedBy, AcknowledgedAt) VALUES
(1,1,'High',DATE_SUB(NOW(),INTERVAL 50 MINUTE),'Open',NULL,NULL),
(2,2,'Medium',DATE_SUB(NOW(),INTERVAL 48 MINUTE),'Acknowledged','1001',DATE_SUB(NOW(),INTERVAL 45 MINUTE)),
(3,3,'Low',DATE_SUB(NOW(),INTERVAL 46 MINUTE),'Resolved','1002',DATE_SUB(NOW(),INTERVAL 44 MINUTE)),
(4,4,'Critical',DATE_SUB(NOW(),INTERVAL 44 MINUTE),'Open',NULL,NULL),
(5,5,'Medium',DATE_SUB(NOW(),INTERVAL 42 MINUTE),'Open',NULL,NULL),
(6,6,'Low',DATE_SUB(NOW(),INTERVAL 40 MINUTE),'Resolved','1003',DATE_SUB(NOW(),INTERVAL 38 MINUTE)),
(7,7,'High',DATE_SUB(NOW(),INTERVAL 38 MINUTE),'Acknowledged','1004',DATE_SUB(NOW(),INTERVAL 35 MINUTE)),
(8,8,'Medium',DATE_SUB(NOW(),INTERVAL 36 MINUTE),'Open',NULL,NULL),
(9,9,'Low',DATE_SUB(NOW(),INTERVAL 34 MINUTE),'Open',NULL,NULL),
(10,10,'Critical',DATE_SUB(NOW(),INTERVAL 32 MINUTE),'Resolved','1005',DATE_SUB(NOW(),INTERVAL 30 MINUTE)),
(11,11,'High',DATE_SUB(NOW(),INTERVAL 30 MINUTE),'Open',NULL,NULL),
(12,12,'Medium',DATE_SUB(NOW(),INTERVAL 28 MINUTE),'Acknowledged','1006',DATE_SUB(NOW(),INTERVAL 25 MINUTE)),
(13,13,'Low',DATE_SUB(NOW(),INTERVAL 26 MINUTE),'Open',NULL,NULL),
(14,14,'High',DATE_SUB(NOW(),INTERVAL 24 MINUTE),'Resolved','1007',DATE_SUB(NOW(),INTERVAL 22 MINUTE)),
(15,15,'Medium',DATE_SUB(NOW(),INTERVAL 22 MINUTE),'Open',NULL,NULL),
(16,16,'Low',DATE_SUB(NOW(),INTERVAL 20 MINUTE),'Acknowledged','1008',DATE_SUB(NOW(),INTERVAL 17 MINUTE)),
(17,17,'Critical',DATE_SUB(NOW(),INTERVAL 18 MINUTE),'Open',NULL,NULL),
(18,18,'High',DATE_SUB(NOW(),INTERVAL 16 MINUTE),'Open',NULL,NULL),
(19,19,'Medium',DATE_SUB(NOW(),INTERVAL 14 MINUTE),'Resolved','1009',DATE_SUB(NOW(),INTERVAL 12 MINUTE)),
(20,20,'Low',DATE_SUB(NOW(),INTERVAL 12 MINUTE),'Open',NULL,NULL);

INSERT IGNORE INTO CareTeamAssignment (AssignmentID, PatientID, NurseID, AssignedFrom) VALUES
(1,1,1001,NOW()),(2,2,1002,NOW()),(3,3,1003,NOW()),(4,4,1004,NOW()),(5,5,1005,NOW()),
(6,6,1006,NOW()),(7,7,1007,NOW()),(8,8,1008,NOW()),(9,9,1009,NOW()),(10,10,1010,NOW()),
(11,11,1011,NOW()),(12,12,1012,NOW()),(13,13,1013,NOW()),(14,14,1014,NOW()),(15,15,1015,NOW()),
(16,16,1016,NOW()),(17,17,1017,NOW()),(18,18,1018,NOW()),(19,19,1019,NOW()),(20,20,1020,NOW());

COMMIT;
