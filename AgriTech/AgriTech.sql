IF DB_ID(N'AgriTechDB') IS NULL
BEGIN
    CREATE DATABASE AgriTechDB;
END;
GO

USE AgriTechDB;
GO

IF OBJECT_ID(N'dbo.Farmer', N'U') IS NULL
CREATE TABLE dbo.Farmer (
    FarmerID INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Farmer PRIMARY KEY,
    Name NVARCHAR(120) NOT NULL,
    Phone NVARCHAR(20) NOT NULL CONSTRAINT UQ_Farmer_Phone UNIQUE,
    Email NVARCHAR(254) NOT NULL CONSTRAINT UQ_Farmer_Email UNIQUE,
    Address NVARCHAR(250) NOT NULL
);
GO
IF OBJECT_ID(N'dbo.Plot', N'U') IS NULL
CREATE TABLE dbo.Plot (
    PlotID INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Plot PRIMARY KEY,
    FarmerID INT NOT NULL,
    PlotName NVARCHAR(100) NOT NULL,
    Location NVARCHAR(200) NOT NULL,
    AreaAcres DECIMAL(10,2) NOT NULL CONSTRAINT CK_Plot_Area CHECK (AreaAcres > 0),
    SoilType NVARCHAR(60) NOT NULL,
    CONSTRAINT UQ_Plot_Farmer_PlotName UNIQUE (FarmerID, PlotName),
    CONSTRAINT FK_Plot_Farmer FOREIGN KEY (FarmerID) REFERENCES dbo.Farmer(FarmerID)
);
GO
IF OBJECT_ID(N'dbo.Crop', N'U') IS NULL
CREATE TABLE dbo.Crop (
    CropID INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Crop PRIMARY KEY,
    CropName NVARCHAR(80) NOT NULL,
    Variety NVARCHAR(80) NOT NULL,
    DurationDays INT NOT NULL CONSTRAINT CK_Crop_Duration CHECK (DurationDays > 0),
    CONSTRAINT UQ_Crop_Name_Variety UNIQUE (CropName, Variety)
);
GO
IF OBJECT_ID(N'dbo.[Input]', N'U') IS NULL
CREATE TABLE dbo.[Input] (
    InputID INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Input PRIMARY KEY,
    InputName NVARCHAR(100) NOT NULL CONSTRAINT UQ_Input_InputName UNIQUE,
    InputType NVARCHAR(30) NOT NULL,
    IsRestricted BIT NOT NULL CONSTRAINT DF_Input_IsRestricted DEFAULT (0),
    CONSTRAINT CK_Input_Type CHECK (InputType IN (N'Fertilizer', N'Pesticide', N'Seed', N'Irrigation', N'Other'))
);
GO
IF OBJECT_ID(N'dbo.Buyer', N'U') IS NULL
CREATE TABLE dbo.Buyer (
    BuyerID INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Buyer PRIMARY KEY,
    Name NVARCHAR(120) NOT NULL,
    Phone NVARCHAR(20) NOT NULL CONSTRAINT UQ_Buyer_Phone UNIQUE,
    Email NVARCHAR(254) NOT NULL CONSTRAINT UQ_Buyer_Email UNIQUE,
    Address NVARCHAR(250) NOT NULL
);
GO
IF OBJECT_ID(N'dbo.CropCycle', N'U') IS NULL
CREATE TABLE dbo.CropCycle (
    CycleID INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_CropCycle PRIMARY KEY,
    PlotID INT NOT NULL,
    CropID INT NOT NULL,
    StartDate DATE NOT NULL,
    ExpectedHarvestDate DATE NOT NULL,
    ActualHarvestDate DATE NULL,
    HarvestedQuantity DECIMAL(12,2) NOT NULL CONSTRAINT DF_CropCycle_Harvested DEFAULT (0),
    Status NVARCHAR(20) NOT NULL CONSTRAINT DF_CropCycle_Status DEFAULT N'Planned',
    CONSTRAINT CK_CropCycle_Dates CHECK (ExpectedHarvestDate >= StartDate),
    CONSTRAINT CK_CropCycle_Harvested CHECK (HarvestedQuantity >= 0),
    CONSTRAINT CK_CropCycle_Status CHECK (Status IN (N'Planned', N'Sown', N'Harvested', N'Sold')),
    CONSTRAINT FK_CropCycle_Plot FOREIGN KEY (PlotID) REFERENCES dbo.Plot(PlotID),
    CONSTRAINT FK_CropCycle_Crop FOREIGN KEY (CropID) REFERENCES dbo.Crop(CropID)
);
GO
IF OBJECT_ID(N'dbo.InputUsage', N'U') IS NULL
CREATE TABLE dbo.InputUsage (
    UsageID INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_InputUsage PRIMARY KEY,
    CycleID INT NOT NULL,
    InputID INT NOT NULL,
    Quantity DECIMAL(12,2) NOT NULL CONSTRAINT CK_InputUsage_Quantity CHECK (Quantity > 0),
    Cost DECIMAL(14,2) NOT NULL CONSTRAINT CK_InputUsage_Cost CHECK (Cost >= 0),
    UsageDate DATE NOT NULL,
    CONSTRAINT FK_InputUsage_CropCycle FOREIGN KEY (CycleID) REFERENCES dbo.CropCycle(CycleID),
    CONSTRAINT FK_InputUsage_Input FOREIGN KEY (InputID) REFERENCES dbo.[Input](InputID)
);
GO
IF OBJECT_ID(N'dbo.ProduceLot', N'U') IS NULL
CREATE TABLE dbo.ProduceLot (
    LotID INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_ProduceLot PRIMARY KEY,
    CycleID INT NOT NULL,
    LotCode NVARCHAR(40) NOT NULL CONSTRAINT UQ_ProduceLot_LotCode UNIQUE,
    Quantity DECIMAL(12,2) NOT NULL CONSTRAINT CK_ProduceLot_Quantity CHECK (Quantity > 0),
    AvailableQuantity DECIMAL(12,2) NOT NULL,
    ReservePrice DECIMAL(12,2) NOT NULL CONSTRAINT CK_ProduceLot_Reserve CHECK (ReservePrice > 0),
    CreatedAt DATETIME2(0) NOT NULL CONSTRAINT DF_ProduceLot_CreatedAt DEFAULT SYSUTCDATETIME(),
    CONSTRAINT CK_ProduceLot_Available CHECK (AvailableQuantity >= 0 AND AvailableQuantity <= Quantity),
    CONSTRAINT FK_ProduceLot_CropCycle FOREIGN KEY (CycleID) REFERENCES dbo.CropCycle(CycleID)
);
GO
IF OBJECT_ID(N'dbo.Sale', N'U') IS NULL
CREATE TABLE dbo.Sale (
    SaleID INT IDENTITY(1,1) NOT NULL CONSTRAINT PK_Sale PRIMARY KEY,
    LotID INT NOT NULL,
    BuyerID INT NOT NULL,
    Quantity DECIMAL(12,2) NOT NULL CONSTRAINT CK_Sale_Quantity CHECK (Quantity > 0),
    SalePrice DECIMAL(12,2) NOT NULL CONSTRAINT CK_Sale_Price CHECK (SalePrice > 0),
    CommissionRate DECIMAL(6,5) NOT NULL CONSTRAINT CK_Sale_CommissionRate CHECK (CommissionRate >= 0 AND CommissionRate <= 1),
    CommissionAmount DECIMAL(14,2) NOT NULL CONSTRAINT CK_Sale_CommissionAmount CHECK (CommissionAmount >= 0),
    SoldAt DATETIME2(0) NOT NULL CONSTRAINT DF_Sale_SoldAt DEFAULT SYSUTCDATETIME(),
    CONSTRAINT FK_Sale_ProduceLot FOREIGN KEY (LotID) REFERENCES dbo.ProduceLot(LotID),
    CONSTRAINT FK_Sale_Buyer FOREIGN KEY (BuyerID) REFERENCES dbo.Buyer(BuyerID)
);
GO
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_CropCycle_Plot_Dates' AND object_id = OBJECT_ID(N'dbo.CropCycle'))
    CREATE INDEX IX_CropCycle_Plot_Dates ON dbo.CropCycle(PlotID, StartDate, ExpectedHarvestDate);
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_InputUsage_Cycle' AND object_id = OBJECT_ID(N'dbo.InputUsage'))
    CREATE INDEX IX_InputUsage_Cycle ON dbo.InputUsage(CycleID);
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_ProduceLot_Cycle' AND object_id = OBJECT_ID(N'dbo.ProduceLot'))
    CREATE INDEX IX_ProduceLot_Cycle ON dbo.ProduceLot(CycleID);
IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = N'IX_Sale_Lot' AND object_id = OBJECT_ID(N'dbo.Sale'))
    CREATE INDEX IX_Sale_Lot ON dbo.Sale(LotID);
GO

USE AgriTechDB;
GO

IF NOT EXISTS (SELECT 1 FROM dbo.Farmer)
BEGIN
    SET XACT_ABORT ON;
    BEGIN TRANSACTION;

    SET IDENTITY_INSERT dbo.Farmer ON;
    INSERT INTO dbo.Farmer (FarmerID, Name, Phone, Email, Address) VALUES
    (1,N'Ravi Kumar',N'9000000001',N'ravi@example.test',N'Dindigul, Tamil Nadu'),
    (2,N'Meena Devi',N'9000000002',N'meena@example.test',N'Madurai, Tamil Nadu'),
    (3,N'Arun Prakash',N'9000000003',N'arun@example.test',N'Thiruchirappalli, Tamil Nadu'),
    (4,N'Selvi',N'9000000004',N'selvi@example.test',N'Theni, Tamil Nadu'),
    (5,N'Karthik',N'9000000005',N'karthik@example.test',N'Karur, Tamil Nadu');
    SET IDENTITY_INSERT dbo.Farmer OFF;

    SET IDENTITY_INSERT dbo.Plot ON;
    INSERT INTO dbo.Plot (PlotID, FarmerID, PlotName, Location, AreaAcres, SoilType) VALUES
    (1,1,N'North Field',N'Dindigul',2.00,N'Black'),
    (2,2,N'Lake View',N'Madurai',1.50,N'Red'),
    (3,3,N'East Farm',N'Trichy',3.00,N'Alluvial'),
    (4,4,N'Green Plot',N'Theni',2.50,N'Loamy'),
    (5,5,N'Canal Side',N'Karur',1.20,N'Clay');
    SET IDENTITY_INSERT dbo.Plot OFF;

    SET IDENTITY_INSERT dbo.Crop ON;
    INSERT INTO dbo.Crop (CropID, CropName, Variety, DurationDays) VALUES
    (1,N'Paddy',N'ADT-43',120),
    (2,N'Tomato',N'PKM-1',110),
    (3,N'Groundnut',N'VRI-2',105),
    (4,N'Pearl Millet',N'CO-9',90),
    (5,N'Onion',N'CO-5',100);
    SET IDENTITY_INSERT dbo.Crop OFF;

    SET IDENTITY_INSERT dbo.[Input] ON;
    INSERT INTO dbo.[Input] (InputID, InputName, InputType, IsRestricted) VALUES
    (1,N'Farm Compost',N'Fertilizer',0),
    (2,N'Urea',N'Fertilizer',0),
    (3,N'Restricted Pesticide A',N'Pesticide',1),
    (4,N'Neem Oil',N'Pesticide',0),
    (5,N'Drip Irrigation Service',N'Irrigation',0);
    SET IDENTITY_INSERT dbo.[Input] OFF;

    SET IDENTITY_INSERT dbo.Buyer ON;
    INSERT INTO dbo.Buyer (BuyerID, Name, Phone, Email, Address) VALUES
    (1,N'Fresh Mart',N'9100000001',N'freshmart@example.test',N'Dindigul'),
    (2,N'Green Basket',N'9100000002',N'greenbasket@example.test',N'Madurai'),
    (3,N'City Wholesale',N'9100000003',N'citywholesale@example.test',N'Trichy'),
    (4,N'Farm Gate Traders',N'9100000004',N'farmgate@example.test',N'Theni'),
    (5,N'Anbu Stores',N'9100000005',N'anbu@example.test',N'Karur');
    SET IDENTITY_INSERT dbo.Buyer OFF;

    SET IDENTITY_INSERT dbo.CropCycle ON;
    INSERT INTO dbo.CropCycle (CycleID, PlotID, CropID, StartDate, ExpectedHarvestDate, ActualHarvestDate, HarvestedQuantity, Status) VALUES
    (1,1,1,'2025-01-01','2025-04-30','2025-05-02',2500,N'Sold'),
    (2,2,2,'2025-02-01','2025-05-20','2025-05-22',1800,N'Sold'),
    (3,3,3,'2025-03-01','2025-06-15','2025-06-16',900,N'Sold'),
    (4,4,4,'2025-04-01','2025-07-01','2025-07-03',1200,N'Sold'),
    (5,5,5,'2025-05-01','2025-08-15','2025-08-16',1500,N'Sold');
    SET IDENTITY_INSERT dbo.CropCycle OFF;

    SET IDENTITY_INSERT dbo.InputUsage ON;
    INSERT INTO dbo.InputUsage (UsageID, CycleID, InputID, Quantity, Cost, UsageDate) VALUES
    (1,1,1,100,2000,'2025-01-10'), (2,1,2,40,1500,'2025-02-01'), (3,1,3,5,1000,'2025-03-20'),
    (4,2,1,80,1800,'2025-02-10'), (5,2,2,35,1400,'2025-03-01'), (6,2,4,8,900,'2025-04-01'),
    (7,3,1,60,1600,'2025-03-10'), (8,3,2,30,1200,'2025-04-01'), (9,3,3,4,800,'2025-05-01'),
    (10,4,1,70,1700,'2025-04-10'), (11,4,2,25,1100,'2025-05-01'), (12,4,4,6,700,'2025-05-20'),
    (13,5,1,50,1500,'2025-05-10'), (14,5,2,20,900,'2025-06-01'), (15,5,3,3,650,'2025-07-01');
    SET IDENTITY_INSERT dbo.InputUsage OFF;

    SET IDENTITY_INSERT dbo.ProduceLot ON;
    INSERT INTO dbo.ProduceLot (LotID, CycleID, LotCode, Quantity, AvailableQuantity, ReservePrice) VALUES
    (1,1,N'LOT-PAD-001',2500,0,20.00),
    (2,2,N'LOT-TOM-001',1800,0,35.00),
    (3,3,N'LOT-GND-001',900,0,60.00),
    (4,4,N'LOT-MIL-001',1200,0,28.00),
    (5,5,N'LOT-ONI-001',1500,0,25.00);
    SET IDENTITY_INSERT dbo.ProduceLot OFF;

    SET IDENTITY_INSERT dbo.Sale ON;
    INSERT INTO dbo.Sale (SaleID, LotID, BuyerID, Quantity, SalePrice, CommissionRate, CommissionAmount, SoldAt) VALUES
    (1,1,1,700,22.00,0.05,770.00,'2025-05-03'), (2,1,2,800,21.50,0.05,860.00,'2025-05-04'), (3,1,3,1000,23.00,0.05,1150.00,'2025-05-05'),
    (4,2,2,500,38.00,0.05,950.00,'2025-05-23'), (5,2,3,600,39.00,0.05,1170.00,'2025-05-24'), (6,2,4,700,40.00,0.05,1400.00,'2025-05-25'),
    (7,3,3,300,65.00,0.05,975.00,'2025-06-17'), (8,3,4,300,64.00,0.05,960.00,'2025-06-18'), (9,3,5,300,66.00,0.05,990.00,'2025-06-19'),
    (10,4,4,400,30.00,0.05,600.00,'2025-07-04'), (11,4,5,400,31.00,0.05,620.00,'2025-07-05'), (12,4,1,400,29.00,0.05,580.00,'2025-07-06'),
    (13,5,5,500,28.00,0.05,700.00,'2025-08-17'), (14,5,1,500,27.00,0.05,675.00,'2025-08-18'), (15,5,2,500,29.00,0.05,725.00,'2025-08-19');
    SET IDENTITY_INSERT dbo.Sale OFF;

    COMMIT TRANSACTION;
END;
GO

USE AgriTechDB;
GO

CREATE OR ALTER VIEW dbo.vw_CropCycleFinancials
AS
WITH InputCosts AS (
    SELECT CycleID, SUM(Cost) AS InputCost
    FROM dbo.InputUsage
    GROUP BY CycleID
), SalesTotals AS (
    SELECT pl.CycleID,
           SUM(s.Quantity * s.SalePrice) AS Revenue,
           SUM(s.CommissionAmount) AS Commission
    FROM dbo.ProduceLot pl
    INNER JOIN dbo.Sale s ON s.LotID = pl.LotID
    GROUP BY pl.CycleID
)
SELECT cc.CycleID, c.CropName, cc.HarvestedQuantity, p.AreaAcres,
       CAST(cc.HarvestedQuantity / NULLIF(p.AreaAcres, 0) AS DECIMAL(18,2)) AS YieldPerAcre,
       CAST(COALESCE(ic.InputCost, 0) AS DECIMAL(14,2)) AS InputCost,
       CAST(COALESCE(st.Revenue, 0) AS DECIMAL(14,2)) AS Revenue,
       CAST(COALESCE(st.Commission, 0) AS DECIMAL(14,2)) AS Commission,
       CAST(COALESCE(st.Revenue, 0) - COALESCE(ic.InputCost, 0) - COALESCE(st.Commission, 0) AS DECIMAL(14,2)) AS Profit
FROM dbo.CropCycle cc
INNER JOIN dbo.Crop c ON c.CropID = cc.CropID
INNER JOIN dbo.Plot p ON p.PlotID = cc.PlotID
LEFT JOIN InputCosts ic ON ic.CycleID = cc.CycleID
LEFT JOIN SalesTotals st ON st.CycleID = cc.CycleID;
GO

SELECT CropName, SUM(HarvestedQuantity) AS HarvestedQuantity,
       SUM(AreaAcres) AS TotalAreaAcres,
       CAST(SUM(HarvestedQuantity) / NULLIF(SUM(AreaAcres), 0) AS DECIMAL(18,2)) AS YieldPerAcre
FROM dbo.CropCycle cc
JOIN dbo.Crop c ON c.CropID = cc.CropID
JOIN dbo.Plot p ON p.PlotID = cc.PlotID
WHERE HarvestedQuantity > 0
GROUP BY CropName
ORDER BY YieldPerAcre DESC;
GO

SELECT CycleID, CropName, InputCost, Revenue, Commission, Profit
FROM dbo.vw_CropCycleFinancials
ORDER BY CycleID;
GO

SELECT CropName, SUM(Revenue) AS Revenue, SUM(InputCost) AS InputCost,
       SUM(Commission) AS Commission, SUM(Profit) AS Profit
FROM dbo.vw_CropCycleFinancials
GROUP BY CropName
ORDER BY Profit DESC, CropName;
GO
