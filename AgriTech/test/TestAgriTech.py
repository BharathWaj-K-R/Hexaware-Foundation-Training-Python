from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest

from dao.BusinessRules import (
    EnsureNoOverlap,
    EnsureRestrictedPesticideSafe,
    EnsureLotQuantity,
    EnsureSalePrice,
    ValidateTransition,
    CalculateFinancials,
    CalculateYieldPerAcre,
    ValidateRequiredText,
    ValidateDateRange,
)
from dao.AgriTechServiceImpl import AgriTechServiceImpl, DBConnUtil
from exception import (
    InputValidationException,
    RecordNotFoundException,
    OverlappingCropCycleException,
    RestrictedPesticideWindowException,
    ProduceLotQuantityException,
    SaleBelowReservePriceException,
    InvalidLifecycleTransitionException,
)
class FakeReader:
    def GetActor(self): return "Test User"
    def GetCommissionRate(self): return Decimal("0.05")

class FakeMongo:
    def LogOperation(self, *args, **kwargs): return {"inserted_id": "test"}
    def GetRecentLogs(self, limit=50): return []
    def FindByRecordID(self, record_id): return []
    def FindByDateRange(self, start, end): return []
    def CountByOperation(self): return []

class FakeCursor:
    def __init__(self, columns, rows):
        self.description = [(name,) for name in columns]
        self._rows = rows
    def execute(self, sql, params=()): self.sql, self.params = sql, params
    def fetchall(self): return self._rows
    def close(self): pass

class FakeConnection:
    def __init__(self,
         columns,
         rows): self.cursor_value = FakeCursor(columns,
         rows)
    def cursor(self): return self.cursor_value
    def commit(self): pass
    def rollback(self): pass


def test_br1_allows_non_overlapping_crop_cycles():
    EnsureNoOverlap([(date(2026,
                     1,
                     1),
                 date(2026,
                     2,
                     1))],
         date(2026,
             2,
             2),
         date(2026,
             3,
             1))

def test_br1_rejects_overlapping_crop_cycles():
    with pytest.raises(OverlappingCropCycleException):
        EnsureNoOverlap([(date(2026,
                         1,
                         1),
                     date(2026,
                         2,
                         1))],
             date(2026,
                 1,
                 20),
             date(2026,
                 3,
                 1))

def test_br2_allows_restricted_pesticide_more_than_14_days_before_harvest():
    EnsureRestrictedPesticideSafe(True,
         "Pesticide",
         date(2026,
             1,
             1),
         date(2026,
             1,
             20))

def test_br2_rejects_restricted_pesticide_14_days_before_harvest():
    with pytest.raises(RestrictedPesticideWindowException):
        EnsureRestrictedPesticideSafe(True,
             "Pesticide",
             date(2026,
                 1,
                 6),
             date(2026,
                 1,
                 20))

def test_br2_does_not_apply_to_unrestricted_pesticide():
    EnsureRestrictedPesticideSafe(False,
         "Pesticide",
         date(2026,
             1,
             18),
         date(2026,
             1,
             20))

def test_br3_allows_lot_within_remaining_harvest_quantity():
    EnsureLotQuantity(Decimal("100"), Decimal("40"), Decimal("60"))

def test_br3_rejects_lot_exceeding_harvest_quantity():
    with pytest.raises(ProduceLotQuantityException):
        EnsureLotQuantity(Decimal("100"), Decimal("70"), Decimal("40"))

def test_br4_allows_sale_at_reserve_price():
    EnsureSalePrice(Decimal("25.00"), Decimal("25.00"))

def test_br4_allows_sale_above_reserve_price():
    EnsureSalePrice(Decimal("26.50"), Decimal("25.00"))

def test_br4_rejects_sale_below_reserve_price():
    with pytest.raises(SaleBelowReservePriceException):
        EnsureSalePrice(Decimal("24.99"), Decimal("25.00"))

def test_lifecycle_planned_to_sown_is_valid():
    ValidateTransition("Planned", "Sown")

def test_lifecycle_sown_to_harvested_is_valid():
    ValidateTransition("Sown", "Harvested")

def test_lifecycle_planned_to_harvested_is_rejected():
    with pytest.raises(InvalidLifecycleTransitionException):
        ValidateTransition("Planned", "Harvested")

def test_profit_calculation_dataset_one():
    result = CalculateFinancials("50000", "15000", "2500")
    assert result["profit"] == Decimal("32500")

def test_profit_calculation_dataset_two():
    result = CalculateFinancials("12000", "3500", "600")
    assert result["profit"] == Decimal("7900")

def test_yield_per_acre_calculation():
    assert CalculateYieldPerAcre("2500", "2.5") == Decimal("1000")

def test_yield_report_returns_expected_rows():
    connection = FakeConnection(["crop_name",
             "harvested_quantity",
             "total_area_acres",
             "yield_per_acre"],

                                [("Paddy",
                                             Decimal("2500"),
                                             Decimal("2.5"),
                                             Decimal("1000.00"))])
    service = AgriTechServiceImpl(FakeReader(), FakeMongo())
    with patch.object(DBConnUtil, "GetConnection", return_value=connection):
        rows = service.ReportYieldPerAcre()
    assert rows == [{"crop_name": "Paddy",
             "harvested_quantity": Decimal("2500"),

                     "total_area_acres": Decimal("2.5"),
                              "yield_per_acre": Decimal("1000.00")}]

def test_cost_revenue_report_returns_expected_financials():
    connection = FakeConnection(["cycle_id",
             "crop_name",
             "input_cost",
             "revenue",
             "commission",
             "profit"],

                                [(1,
                                             "Paddy",
                                             Decimal("4500"),
                                             Decimal("55000"),
                                             Decimal("2750"),
                                             Decimal("47750"))])
    service = AgriTechServiceImpl(FakeReader(), FakeMongo())
    with patch.object(DBConnUtil, "GetConnection", return_value=connection):
        rows = service.ReportCostVsRevenue()
    assert rows[0]["profit"] == Decimal("47750")
    assert rows[0]["revenue"] == Decimal("55000")

def test_most_profitable_crops_report_returns_ranked_rows():
    connection = FakeConnection(["crop_name",
             "revenue",
             "input_cost",
             "commission",
             "profit"],

                                [("Paddy",
                                             Decimal("55000"),
                                             Decimal("4500"),
                                             Decimal("2750"),
                                             Decimal("47750")),

                                 ("Onion",
                                              Decimal("20000"),
                                              Decimal("3000"),
                                              Decimal("1000"),
                                              Decimal("16000"))])
    service = AgriTechServiceImpl(FakeReader(), FakeMongo())
    with patch.object(DBConnUtil, "GetConnection", return_value=connection):
        rows = service.ReportMostProfitableCrops()
    assert rows[0]["crop_name"] == "Paddy"
    assert rows[0]["profit"] > rows[1]["profit"]

def test_missing_cycle_raises_not_found_exception():
    service = AgriTechServiceImpl(FakeReader(), FakeMongo())
    with patch.object(
        DBConnUtil,
        "GetConnection",
        return_value=FakeConnection([], []),
    ):
        with pytest.raises(RecordNotFoundException):
            service.GetCropCycleProfit(99999)

def test_empty_required_text_is_rejected():
    with pytest.raises(InputValidationException):
        ValidateRequiredText("   ", "Farmer name")

def test_invalid_date_range_is_rejected():
    with pytest.raises(InputValidationException):
        ValidateDateRange(date(2026, 2, 1), date(2026, 1, 1))

def test_zero_area_is_rejected_for_yield_calculation():
    with pytest.raises(InputValidationException):
        CalculateYieldPerAcre("100", "0")

class SaleCursor:
    def __init__(self,
         lot_available=100,
         lot_totals=(100,
             0),
         harvested_quantity=100):
        self.current = None
        self.executed = []
        self.lot_available = Decimal(str(lot_available))
        self.lot_totals = tuple(Decimal(str(value)) for value in lot_totals)
        self.harvested_quantity = Decimal(str(harvested_quantity))
    def execute(self, sql, params=()):
        self.executed.append((sql, params))
        if "SELECT 1 FROM dbo.Buyer" in sql:
            self.current = (1,)
        elif "SELECT ReservePrice, AvailableQuantity, CycleID" in sql:
            self.current = (Decimal("25.00"), self.lot_available, 3)
        elif "INSERT INTO dbo.Sale" in sql:
            self.current = (42,)
        elif "SELECT COALESCE(SUM(Quantity)" in sql:
            self.current = self.lot_totals
        elif "SELECT HarvestedQuantity FROM dbo.CropCycle" in sql:
            self.current = (self.harvested_quantity,)
        else:
            self.current = None
    def fetchone(self):
        current, self.current = self.current, None
        return current
    def fetchall(self): return []
    def close(self): pass

class SaleConnection:
    def __init__(self,
         lot_available=100,
         lot_totals=(100,
             0),
         harvested_quantity=100):
        self.fake_cursor = SaleCursor(lot_available,
             lot_totals,
             harvested_quantity)
        self.commits = 0
        self.rollbacks = 0
    def cursor(self): return self.fake_cursor
    def commit(self): self.commits += 1
    def rollback(self): self.rollbacks += 1


def test_sale_transaction_commits_sale_and_inventory_update():
    from entity.Sale import Sale
    connection = SaleConnection()
    service = AgriTechServiceImpl(FakeReader(), FakeMongo())
    with patch.object(DBConnUtil, "GetConnection", return_value=connection):
        sale_id = service.RecordSale(Sale(LotID=1,
                 BuyerID=1,
                 Quantity=Decimal("10"),
                 SalePrice=Decimal("30")))
    assert sale_id == 42
    assert connection.commits == 1
    assert connection.rollbacks == 0
    sql_statements = [statement for statement,
         _ in connection.fake_cursor.executed]
    assert any(
        "INSERT INTO dbo.Sale" in statement
        for statement in sql_statements
    )
    assert any(
        "UPDATE dbo.ProduceLot" in statement
        for statement in sql_statements
    )


def test_sale_transaction_rolls_back_when_reserve_rule_fails():
    from entity.Sale import Sale
    connection = SaleConnection()
    service = AgriTechServiceImpl(FakeReader(), FakeMongo())
    with patch.object(DBConnUtil, "GetConnection", return_value=connection):
        with pytest.raises(SaleBelowReservePriceException):
            service.RecordSale(Sale(LotID=1,
                     BuyerID=1,
                     Quantity=Decimal("10"),
                     SalePrice=Decimal("20")))
    assert connection.commits == 0
    assert connection.rollbacks == 1


def test_sale_marks_crop_cycle_sold_when_all_harvested_produce_is_sold():
    from entity.Sale import Sale
    connection = SaleConnection(lot_available=Decimal("100"),
         lot_totals=(100,
             0),
         harvested_quantity=100)
    service = AgriTechServiceImpl(FakeReader(), FakeMongo())
    with patch.object(DBConnUtil, "GetConnection", return_value=connection):
        service.RecordSale(Sale(LotID=1,
                 BuyerID=1,
                 Quantity=Decimal("100"),
                 SalePrice=Decimal("30")))
    assert any("UPDATE dbo.CropCycle SET Status = 'Sold'" in statement
               for statement, _ in connection.fake_cursor.executed)


def test_sale_does_not_mark_crop_cycle_sold_before_all_harvest_is_lotted():
    from entity.Sale import Sale
    connection = SaleConnection(lot_available=Decimal("100"),
         lot_totals=(80,
             0),
         harvested_quantity=100)
    service = AgriTechServiceImpl(FakeReader(), FakeMongo())
    with patch.object(DBConnUtil, "GetConnection", return_value=connection):
        service.RecordSale(Sale(LotID=1,
                 BuyerID=1,
                 Quantity=Decimal("100"),
                 SalePrice=Decimal("30")))
    assert not any("UPDATE dbo.CropCycle SET Status = 'Sold'" in statement
                   for statement, _ in connection.fake_cursor.executed)


def test_console_menu_survives_invalid_choice_and_exits_cleanly(monkeypatch,
     capsys):
    from MainModule2 import MainModule
    from util.DBConnUtil import DBConnUtil
    from util.MongoConnUtil import MongoConnUtil

    class MenuReader:
        def GetActor(self):
            return "Tester"

    class MenuService:
        LastAuditWarning = None

    inputs = iter(["not-a-menu-option", "0"])
    monkeypatch.setattr("builtins.input", lambda _prompt="": next(inputs))
    monkeypatch.setattr(DBConnUtil, "CloseConnection", lambda: None)
    monkeypatch.setattr(MongoConnUtil, "CloseClient", lambda: None)

    MainModule(Service=MenuService(), Properties=MenuReader()).Run()
    output = capsys.readouterr().out
    assert "Invalid menu choice" in output
    assert "Exiting AgriTech" in output
