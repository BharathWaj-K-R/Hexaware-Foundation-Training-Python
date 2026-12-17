from datetime import date
from decimal import Decimal

from dao.IAgriTechService import IAgriTechService
from dao.BusinessRules import (
    EnsureNoOverlap,
    EnsureRestrictedPesticideSafe,
    EnsureLotQuantity,
    EnsureSalePrice,
    ValidateTransition,
    CalculateFinancials,
    ToDecimal,
    ValidateRequiredText,
    ValidateDateRange,
)
from dao.MongoActivityLogService import MongoActivityLogService
from util.DBConnUtil import DBConnUtil
from util.PropertyUtil import PropertyUtil
from exception import InputValidationException, RecordNotFoundException


def _rows_as_dicts(cursor):
    columns = [column[0] for column in (cursor.description or [])]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]

class AgriTechServiceImpl(IAgriTechService):
    Connection = None

    def __init__(self, Properties=None, MongoService=None):
        self.Properties = Properties or PropertyUtil()
        self.MongoService = (
            MongoService or MongoActivityLogService(self.Properties)
        )
        self.LastAuditWarning = None

    def _transaction(self, work):
        self.__class__.Connection = DBConnUtil.GetConnection(
            self.Properties
        )
        cursor = self.__class__.Connection.cursor()
        try:
            result = work(cursor)
            self.__class__.Connection.commit()
            return result
        except Exception:
            self.__class__.Connection.rollback()
            raise
        finally:
            try:
                cursor.close()
            except Exception:
                pass

    def _query(self, sql, params=()):
        self.__class__.Connection = DBConnUtil.GetConnection(
            self.Properties
        )
        cursor = self.__class__.Connection.cursor()
        try:
            cursor.execute(sql, params)
            return _rows_as_dicts(cursor)
        finally:
            cursor.close()

    def _audit(self, operation, record_id, performed_by, details):
        try:
            self.MongoService.LogOperation(operation,
                 record_id,
                 performed_by or self.Properties.GetActor(),
                 details)
            self.LastAuditWarning = None
        except Exception as exc:
            self.LastAuditWarning = (
                "SQL operation succeeded, but MongoDB audit logging failed: "
                f"{exc}"
            )

    @staticmethod
    def _Identifier(value, label):
        try:
            Result = int(value)
        except (TypeError, ValueError) as Exc:
            raise InputValidationException(
                f"{label} must be a positive whole number."
            ) from Exc
        if Result <= 0:
            raise InputValidationException(
                f"{label} must be a positive whole number."
            )
        return Result

    @staticmethod
    def _required(value, label):
        return ValidateRequiredText(value, label)

    def RegisterFarmer(self, farmer, performed_by=None):
        name = self._required(farmer.Name, "Farmer name")
        phone = self._required(farmer.Phone, "Phone")
        email = self._required(farmer.Email, "Email")
        address = self._required(farmer.Address, "Address")
        def work(cur):
            cur.execute((
                'INSERT INTO dbo.Farmer (Name, Phone, Email, Ad'
                'dress) OUTPUT INSERTED.FarmerID VALUES (?, ?, '
                '?, ?)'
            ),
                        (name, phone, email, address))
            return int(cur.fetchone()[0])
        record_id = self._transaction(work)
        self._audit("REGISTER_FARMER",
             record_id,
             performed_by,
             {"name": name,
                 "phone": phone,
                 "email": email})
        return record_id

    def RegisterPlot(self, plot, performed_by=None):
        farmer_id = self._Identifier(plot.FarmerID, "Farmer ID")
        name = self._required(plot.PlotName, "Plot name")
        location = self._required(plot.Location, "Location")
        area = ToDecimal(plot.AreaAcres, "Area in acres", allow_zero=False)
        soil = self._required(plot.SoilType, "Soil type")
        def work(cur):
            cur.execute("SELECT 1 FROM dbo.Farmer WHERE FarmerID = ?",
                 (farmer_id,
                    ))
            if cur.fetchone() is None:
                raise RecordNotFoundException(
                    f"Farmer {farmer_id} was not found."
                )
            cur.execute((
                'INSERT INTO dbo.Plot (FarmerID, PlotName, Loca'
                'tion, AreaAcres, SoilType) OUTPUT INSERTED.Plo'
                'tID VALUES (?, ?, ?, ?, ?)'
            ),
                        (farmer_id, name, location, area, soil))
            return int(cur.fetchone()[0])
        record_id = self._transaction(work)
        self._audit("REGISTER_PLOT",
             record_id,
             performed_by,
             {"farmer_id": farmer_id,
                 "plot_name": name,
                 "area_acres": str(area)})
        return record_id

    def RegisterCrop(self, crop, performed_by=None):
        name = self._required(crop.CropName, "Crop name")
        variety = self._required(crop.Variety, "Variety")
        try:
            duration = int(crop.DurationDays)
        except (TypeError, ValueError) as exc:
            raise InputValidationException((
                'Crop duration must be a positive whole number '
                'of days.'
            )) from exc
        if duration <= 0:
            raise InputValidationException((
                'Crop duration must be a positive whole number '
                'of days.'
            ))
        def work(cur):
            cur.execute((
                'INSERT INTO dbo.Crop (CropName, Variety, Durat'
                'ionDays) OUTPUT INSERTED.CropID VALUES (?, ?, '
                '?)'
            ),
                        (name, variety, duration))
            return int(cur.fetchone()[0])
        record_id = self._transaction(work)
        self._audit("REGISTER_CROP",
             record_id,
             performed_by,
             {"crop_name": name,
                 "variety": variety})
        return record_id

    def PlanCropCycle(self,
         plot_id,
         crop_id,
         start_date,
         expected_harvest_date,
         performed_by=None):
        ValidateDateRange(start_date, expected_harvest_date)
        def work(cur):
            cur.execute("SELECT 1 FROM dbo.Plot WHERE PlotID = ?",
                 (self._Identifier(plot_id, "Plot ID"),
                    ))
            if cur.fetchone() is None:
                raise RecordNotFoundException(f"Plot {plot_id} was not found.")
            cur.execute("SELECT 1 FROM dbo.Crop WHERE CropID = ?",
                 (self._Identifier(crop_id, "Crop ID"),
                    ))
            if cur.fetchone() is None:
                raise RecordNotFoundException(f"Crop {crop_id} was not found.")
            cur.execute((
                'SELECT StartDate, ExpectedHarvestDate FROM dbo'
                '.CropCycle WITH (UPDLOCK, HOLDLOCK) WHERE Plot'
                'ID = ?'
            ), (self._Identifier(plot_id, "Plot ID"),))
            existing = [(row[0], row[1]) for row in cur.fetchall()]
            EnsureNoOverlap(existing, start_date, expected_harvest_date)
            cur.execute((
                'INSERT INTO dbo.CropCycle (PlotID, CropID, Sta'
                'rtDate, ExpectedHarvestDate, Status) OUTPUT IN'
                "SERTED.CycleID VALUES (?, ?, ?, ?, 'Planned')"
            ),
                        (self._Identifier(plot_id, "Plot ID"),
                                 self._Identifier(crop_id, "Crop ID"),
                                 start_date,
                                 expected_harvest_date))
            return int(cur.fetchone()[0])
        record_id = self._transaction(work)
        self._audit("PLAN_CROP_CYCLE",
             record_id,
             performed_by,
             {"plot_id": self._Identifier(plot_id, "Plot ID"),
                 "crop_id": self._Identifier(crop_id, "Crop ID"),
                 "start_date": str(start_date),
                 "expected_harvest_date": str(expected_harvest_date)})
        return record_id

    def SowCropCycle(self, cycle_id, performed_by=None):
        def work(cur):
            cur.execute((
                'SELECT Status FROM dbo.CropCycle WHERE CycleID'
                ' = ?'
            ), (self._Identifier(cycle_id, "Crop cycle ID"),))
            row = cur.fetchone()
            if row is None:
                raise RecordNotFoundException(
                    f"Crop cycle {cycle_id} was not found."
                )
            ValidateTransition(row[0], "Sown")
            cur.execute((
                "UPDATE dbo.CropCycle SET Status = 'Sown' WHERE"
                ' CycleID = ?'
            ), (self._Identifier(cycle_id, "Crop cycle ID"),))
            return self._Identifier(cycle_id, "Crop cycle ID")
        record_id = self._transaction(work)
        self._audit("SOW_CROP_CYCLE",
             record_id,
             performed_by,
             {"status": "Sown"})
        return record_id

    def LogInputUsage(self, usage, performed_by=None):
        cycle_id = self._Identifier(
            usage.CycleID,
            "Crop cycle ID",
        )
        input_id = self._Identifier(usage.InputID, "Input ID")
        quantity = ToDecimal(usage.Quantity,
             "Input quantity",
             allow_zero=False)
        cost = ToDecimal(usage.Cost, "Input cost")
        usage_date = usage.UsageDate
        if not isinstance(usage_date, date):
            raise InputValidationException("Usage date must be a valid date.")
        def work(cur):
            cur.execute((
                'SELECT ExpectedHarvestDate, Status FROM dbo.Cr'
                'opCycle WHERE CycleID = ?'
            ), (cycle_id,))
            cycle = cur.fetchone()
            if cycle is None:
                raise RecordNotFoundException(
                    f"Crop cycle {cycle_id} was not found."
                )
            if cycle[1] != "Sown":
                raise InputValidationException((
                    'Input usage can only be logged for a crop cycl'
                    'e in Sown status.'
                ))
            cur.execute((
                'SELECT InputType, IsRestricted FROM dbo.[Input'
                '] WHERE InputID = ?'
            ), (input_id,))
            input_row = cur.fetchone()
            if input_row is None:
                raise RecordNotFoundException(
                    f"Input {input_id} was not found."
                )
            EnsureRestrictedPesticideSafe(bool(input_row[1]),
                 input_row[0],
                 usage_date,
                 cycle[0])
            cur.execute((
                'INSERT INTO dbo.InputUsage (CycleID, InputID, '
                'Quantity, Cost, UsageDate) OUTPUT INSERTED.Usa'
                'geID VALUES (?, ?, ?, ?, ?)'
            ),
                        (cycle_id, input_id, quantity, cost, usage_date))
            return int(cur.fetchone()[0])
        record_id = self._transaction(work)
        self._audit("LOG_INPUT_USAGE",
             record_id,
             performed_by,
             {"cycle_id": cycle_id,
                 "input_id": input_id,
                 "quantity": str(quantity),
                 "cost": str(cost)})
        return record_id

    def RecordHarvest(self,
         cycle_id,
         harvested_quantity,
         actual_harvest_date,
         performed_by=None):
        quantity = ToDecimal(harvested_quantity,
             "Harvested quantity",
             allow_zero=False)
        if not isinstance(actual_harvest_date, date):
            raise InputValidationException(
                "Harvest date must be a valid date."
            )
        def work(cur):
            cur.execute((
                'SELECT Status, ExpectedHarvestDate, StartDate '
                'FROM dbo.CropCycle WHERE CycleID = ?'
            ), (self._Identifier(cycle_id, "Crop cycle ID"),))
            row = cur.fetchone()
            if row is None:
                raise RecordNotFoundException(
                    f"Crop cycle {cycle_id} was not found."
                )
            ValidateTransition(row[0], "Harvested")
            if actual_harvest_date < row[2]:
                raise InputValidationException((
                    'Actual harvest date cannot be before the crop-'
                    'cycle start date.'
                ))
            cur.execute((
                'UPDATE dbo.CropCycle SET HarvestedQuantity = ?'
                ", ActualHarvestDate = ?, Status = 'Harvested' "
                'WHERE CycleID = ?'
            ),
                (
                    quantity,
                    actual_harvest_date,
                    self._Identifier(cycle_id, "Crop cycle ID"),
                ),
            )
            return self._Identifier(cycle_id, "Crop cycle ID")
        record_id = self._transaction(work)
        self._audit("RECORD_HARVEST",
             record_id,
             performed_by,
             {"harvested_quantity": str(quantity),
                 "actual_harvest_date": str(actual_harvest_date)})
        return record_id

    def CreateProduceLot(self, lot, performed_by=None):
        cycle_id = self._Identifier(lot.CycleID, "Crop cycle ID")
        lot_code = self._required(lot.LotCode, "Lot code")
        quantity = ToDecimal(lot.Quantity, "Lot quantity", allow_zero=False)
        reserve_price = ToDecimal(lot.ReservePrice,
             "Reserve price",
             allow_zero=False)
        def work(cur):
            cur.execute((
                'SELECT HarvestedQuantity, Status FROM dbo.Crop'
                'Cycle WITH (UPDLOCK, HOLDLOCK) WHERE CycleID ='
                ' ?'
            ), (cycle_id,))
            cycle = cur.fetchone()
            if cycle is None:
                raise RecordNotFoundException(
                    f"Crop cycle {cycle_id} was not found."
                )
            if cycle[1] != "Harvested":
                raise InputValidationException((
                    'Produce lots can only be created after the cro'
                    'p cycle is harvested.'
                ))
            cur.execute((
                'SELECT COALESCE(SUM(Quantity), 0) FROM dbo.Pro'
                'duceLot WHERE CycleID = ?'
            ), (cycle_id,))
            already_lotted = cur.fetchone()[0]
            EnsureLotQuantity(cycle[0], already_lotted, quantity)
            cur.execute((
                'INSERT INTO dbo.ProduceLot (CycleID, LotCode, '
                'Quantity, AvailableQuantity, ReservePrice) OUT'
                'PUT INSERTED.LotID VALUES (?, ?, ?, ?, ?)'
            ),
                        (cycle_id,
                                 lot_code,
                                 quantity,
                                 quantity,
                                 reserve_price))
            return int(cur.fetchone()[0])
        record_id = self._transaction(work)
        self._audit("CREATE_PRODUCE_LOT",
             record_id,
             performed_by,
             {"cycle_id": cycle_id,
                 "lot_code": lot_code,
                 "quantity": str(quantity)})
        return record_id

    def RegisterBuyer(self, buyer, performed_by=None):
        name = self._required(buyer.Name, "Buyer name")
        phone = self._required(buyer.Phone, "Phone")
        email = self._required(buyer.Email, "Email")
        address = self._required(buyer.Address, "Address")
        def work(cur):
            cur.execute((
                'INSERT INTO dbo.Buyer (Name, Phone, Email, Add'
                'ress) OUTPUT INSERTED.BuyerID VALUES (?, ?, ?,'
                ' ?)'
            ),
                        (name, phone, email, address))
            return int(cur.fetchone()[0])
        record_id = self._transaction(work)
        self._audit("REGISTER_BUYER",
             record_id,
             performed_by,
             {"name": name,
                 "email": email})
        return record_id

    def RecordSale(self, sale, performed_by=None):
        lot_id = self._Identifier(sale.LotID, "Produce lot ID")
        buyer_id = self._Identifier(sale.BuyerID, "Buyer ID")
        quantity = ToDecimal(sale.Quantity, "Sale quantity", allow_zero=False)
        sale_price = ToDecimal(sale.SalePrice,
             "Sale price",
             allow_zero=False)
        commission_rate = self.Properties.GetCommissionRate()
        def work(cur):
            cur.execute("SELECT 1 FROM dbo.Buyer WHERE BuyerID = ?",
                 (buyer_id,
                    ))
            if cur.fetchone() is None:
                raise RecordNotFoundException(
                    f"Buyer {buyer_id} was not found."
                )
            cur.execute((
                'SELECT ReservePrice, AvailableQuantity, CycleI'
                'D FROM dbo.ProduceLot WITH (UPDLOCK, HOLDLOCK)'
                ' WHERE LotID = ?'
            ), (lot_id,))
            lot = cur.fetchone()
            if lot is None:
                raise RecordNotFoundException(
                    f"Produce lot {lot_id} was not found."
                )
            EnsureSalePrice(sale_price, lot[0])
            available = ToDecimal(lot[1], "Available quantity")
            if quantity > available:
                raise InputValidationException(
                    f"Sale quantity {quantity} exceeds available lot "
                    f"quantity {available}."
                )
            gross_revenue = quantity * sale_price
            commission_amount = (
                gross_revenue * commission_rate
            ).quantize(Decimal("0.01"))
            cur.execute((
                'INSERT INTO dbo.Sale (LotID, BuyerID, Quantity'
                ', SalePrice, CommissionRate, CommissionAmount)'
                ' OUTPUT INSERTED.SaleID VALUES (?, ?, ?, ?, ?,'
                ' ?)'
            ),
                        (lot_id,
                                 buyer_id,
                                 quantity,
                                 sale_price,
                                 commission_rate,
                                 commission_amount))
            sale_id = int(cur.fetchone()[0])
            remaining = available - quantity
            cur.execute((
                'UPDATE dbo.ProduceLot SET AvailableQuantity = '
                '? WHERE LotID = ?'
            ), (remaining, lot_id))
            if remaining == 0:
                cur.execute((
                    'SELECT COALESCE(SUM(Quantity), 0), COALESCE(SU'
                    'M(AvailableQuantity), 0) FROM dbo.ProduceLot W'
                    'HERE CycleID = ?'
                ), (int(lot[2]),))
                lot_totals = cur.fetchone()
                cur.execute((
                    'SELECT HarvestedQuantity FROM dbo.CropCycle WH'
                    'ERE CycleID = ?'
                ), (int(lot[2]),))
                cycle_harvest = cur.fetchone()
                if (
                    cycle_harvest is not None
                    and lot_totals[0] >= cycle_harvest[0]
                    and lot_totals[1] == 0
                ):
                    cur.execute((
                        "UPDATE dbo.CropCycle SET Status = 'Sold' WHERE"
                        " CycleID = ? AND Status = 'Harvested'"
                    ), (int(lot[2]),))
            return sale_id, gross_revenue, commission_amount, remaining
        result = self._transaction(work)
        sale_id, revenue, commission, remaining = result
        self._audit("RECORD_SALE",
             sale_id,
             performed_by,
             {"lot_id": lot_id,
                 "buyer_id": buyer_id,
                 "quantity": str(quantity),
                 "sale_price": str(sale_price),
                 "revenue": str(revenue),
                 "commission": str(commission),
                 "remaining_lot_quantity": str(remaining)})
        return sale_id

    def GetCropCycleProfit(self, cycle_id):
        rows = self._query("""
            SELECT
                cc.CycleID AS cycle_id,
                c.CropName AS crop_name,
                COALESCE(
                    (SELECT SUM(iu.Cost)
                     FROM dbo.InputUsage iu
                     WHERE iu.CycleID = cc.CycleID),
                    0
                ) AS input_cost,
                COALESCE(
                    (SELECT SUM(s.Quantity * s.SalePrice)
                     FROM dbo.ProduceLot pl
                     JOIN dbo.Sale s ON s.LotID = pl.LotID
                     WHERE pl.CycleID = cc.CycleID),
                    0
                ) AS revenue,
                COALESCE(
                    (SELECT SUM(s.CommissionAmount)
                     FROM dbo.ProduceLot pl
                     JOIN dbo.Sale s ON s.LotID = pl.LotID
                     WHERE pl.CycleID = cc.CycleID),
                    0
                ) AS commission
            FROM dbo.CropCycle cc
            JOIN dbo.Crop c ON c.CropID = cc.CropID
            WHERE cc.CycleID = ?
        """, (self._Identifier(cycle_id, "Crop cycle ID"),))
        if not rows:
            raise RecordNotFoundException(
                f"Crop cycle {cycle_id} was not found."
            )
        row = rows[0]
        amounts = CalculateFinancials(row["revenue"],
             row["input_cost"],
             row["commission"])
        result = {"cycle_id": row["cycle_id"],
             "crop_name": row["crop_name"],
             **amounts}
        self._audit("VIEW_CROP_CYCLE_PROFIT",
             self._Identifier(cycle_id, "Crop cycle ID"),
             None,
             {"crop_name": row["crop_name"]})
        return result

    def ReportYieldPerAcre(self):
        rows = self._query("""
            SELECT
                c.CropName AS crop_name,
                SUM(cc.HarvestedQuantity) AS harvested_quantity,
                SUM(p.AreaAcres) AS total_area_acres,
                CAST(
                    SUM(cc.HarvestedQuantity)
                    / NULLIF(SUM(p.AreaAcres), 0)
                    AS DECIMAL(18, 2)
                ) AS yield_per_acre
            FROM dbo.CropCycle cc JOIN dbo.Crop c ON c.CropID = cc.CropID
            JOIN dbo.Plot p ON p.PlotID = cc.PlotID
            WHERE cc.HarvestedQuantity > 0
            GROUP BY c.CropName ORDER BY yield_per_acre DESC
        """)
        self._audit("REPORT_YIELD_PER_ACRE",
             None,
             None,
             {"rows_returned": len(rows)})
        return rows

    def ReportCostVsRevenue(self):
        rows = self._query("""
            SELECT
                CycleID AS cycle_id,
                CropName AS crop_name,
                InputCost AS input_cost,
                Revenue AS revenue,
                Commission AS commission,
                Profit AS profit
            FROM dbo.vw_CropCycleFinancials ORDER BY CycleID
        """)
        self._audit("REPORT_COST_VS_REVENUE",
             None,
             None,
             {"rows_returned": len(rows)})
        return rows

    def ReportMostProfitableCrops(self):
        rows = self._query("""
            SELECT
                CropName AS crop_name,
                SUM(Revenue) AS revenue,
                SUM(InputCost) AS input_cost,
                SUM(Commission) AS commission,
                SUM(Profit) AS profit
            FROM dbo.vw_CropCycleFinancials
            GROUP BY CropName ORDER BY profit DESC, crop_name
        """)
        self._audit("REPORT_MOST_PROFITABLE_CROPS",
             None,
             None,
             {"rows_returned": len(rows)})
        return rows

    def ListRecords(self, table_name, limit=50):
        allowed = {
            "farmers": (
                'SELECT TOP (?) FarmerID AS id, Name AS name, P'
                'hone AS phone, Email AS email FROM dbo.Farmer '
                'ORDER BY FarmerID DESC'
            ),
            "plots": (
                'SELECT TOP (?) PlotID AS id, FarmerID AS farme'
                'r_id, PlotName AS name, AreaAcres AS area_acre'
                's FROM dbo.Plot ORDER BY PlotID DESC'
            ),
            "crops": (
                'SELECT TOP (?) CropID AS id, CropName AS name,'
                ' Variety AS variety, DurationDays AS duration_'
                'days FROM dbo.Crop ORDER BY CropID DESC'
            ),
            "crop_cycles": (
                'SELECT TOP (?) CycleID AS id, PlotID AS plot_i'
                'd, CropID AS crop_id, StartDate AS start_date,'
                ' ExpectedHarvestDate AS expected_harvest_date,'
                ' HarvestedQuantity AS harvested_quantity, Stat'
                'us AS status FROM dbo.CropCycle ORDER BY Cycle'
                'ID DESC'
            ),
            "buyers": (
                'SELECT TOP (?) BuyerID AS id, Name AS name, Ph'
                'one AS phone, Email AS email FROM dbo.Buyer OR'
                'DER BY BuyerID DESC'
            ),
            "produce_lots": (
                'SELECT TOP (?) LotID AS id, CycleID AS cycle_i'
                'd, LotCode AS lot_code, Quantity AS quantity, '
                'AvailableQuantity AS available_quantity, Reser'
                'vePrice AS reserve_price FROM dbo.ProduceLot O'
                'RDER BY LotID DESC'
            ),
            "inputs": (
                'SELECT TOP (?) InputID AS id, InputName AS nam'
                'e, InputType AS input_type, IsRestricted AS is'
                '_restricted FROM dbo.[Input] ORDER BY InputID'
            ),
            "sales": (
                'SELECT TOP (?) SaleID AS id, LotID AS lot_id, '
                'BuyerID AS buyer_id, Quantity AS quantity, Sal'
                'ePrice AS sale_price, CommissionAmount AS comm'
                'ission FROM dbo.Sale ORDER BY SaleID DESC'
            ),
        }
        if table_name not in allowed:
            raise InputValidationException(
                "Unsupported record list requested."
            )
        rows = self._query(allowed[table_name], (int(limit),))
        self._audit(f"VIEW_{table_name.upper()}",
             None,
             None,
             {"rows_returned": len(rows)})
        return rows

    def GetRecentActivityLogs(self, limit=50):
        return self.MongoService.GetRecentLogs(limit)

    def GetActivityLogsByRecordID(self, record_id):
        return self.MongoService.FindByRecordID(record_id)

    def GetActivityLogsByDateRange(self, start_date, end_date):
        if start_date > end_date:
            raise InputValidationException(
                "Start date cannot be after end date."
            )
        return self.MongoService.FindByDateRange(start_date, end_date)

    def GetActivityCounts(self):
        return self.MongoService.CountByOperation()
