from datetime import date
from decimal import Decimal, InvalidOperation
import json

from dao.AgriTechServiceImpl import AgriTechServiceImpl
from entity.Farmer import Farmer
from entity.Plot import Plot
from entity.Crop import Crop
from entity.InputUsage import InputUsage
from entity.ProduceLot import ProduceLot
from entity.Buyer import Buyer
from entity.Sale import Sale
from exception.AgriTechException import AgriTechException
from util.PropertyUtil import PropertyUtil
from util.DBConnUtil import DBConnUtil
from util.MongoConnUtil import MongoConnUtil


class MainModule:

    def __init__(self, Service=None, Properties=None):
        self.Properties = Properties or PropertyUtil()
        self.Service = Service or AgriTechServiceImpl(self.Properties)
        self.Actor = self.Properties.GetActor()

    @staticmethod
    def _Text(Prompt):
        Value = input(Prompt).strip()
        if not Value:
            raise ValueError("This field cannot be empty.")
        return Value

    @staticmethod
    def _Integer(Prompt, Minimum=1):
        try:
            Value = int(input(Prompt).strip())
        except ValueError as Exc:
            raise ValueError("Enter a whole number.") from Exc
        if Value < Minimum:
            raise ValueError(
                f"Enter a number greater than or equal to {Minimum}."
            )
        return Value

    @staticmethod
    def _Decimal(Prompt, AllowZero=False):
        try:
            Value = Decimal(input(Prompt).strip())
        except (InvalidOperation, ValueError) as Exc:
            raise ValueError("Enter a valid decimal number.") from Exc

        if (
            not Value.is_finite()
            or Value < 0
            or (not AllowZero and Value == 0)
        ):
            Qualifier = (
                "zero or greater" if AllowZero else "greater than zero"
            )
            raise ValueError(f"Enter a value {Qualifier}.")
        return Value

    @staticmethod
    def _Date(Prompt):
        try:
            return date.fromisoformat(input(Prompt).strip())
        except ValueError as Exc:
            raise ValueError(
                "Enter a date in YYYY-MM-DD format."
            ) from Exc

    @staticmethod
    def _PrintRecords(Records):
        if not Records:
            print("No records found.")
            return

        for Record in Records:
            if isinstance(Record, dict):
                SafeRecord = {
                    Key: str(Value) for Key, Value in Record.items()
                }
                print(
                    json.dumps(
                        SafeRecord, ensure_ascii=False, default=str
                    )
                )
            else:
                print(Record)

    @staticmethod
    def _ShowMenu():
        print("\n" + "=" * 66)
        print("       AGRITECH PRECISION FARMING AND FARM-TO-MARKET PLATFORM")
        print("=" * 66)
        print(" 1. Register Farmer        2. Register Plot")
        print(" 3. Register Crop           4. Plan Crop Cycle")
        print(" 5. Sow Crop Cycle          6. Log Input Usage")
        print(" 7. Record Harvest          8. Create Produce Lot")
        print(" 9. Register Buyer         10. Record Sale")
        print("11. Crop Cycle Profit      12. Reports")
        print("13. View Records           14. MongoDB Activity Log")
        print(" 0. Exit")
        print("-" * 66)

    def _RegisterFarmer(self):
        Entity = Farmer(
            Name=self._Text("Farmer name: "),
            Phone=self._Text("Phone: "),
            Email=self._Text("Email: "),
            Address=self._Text("Address: "),
        )
        RecordID = self.Service.RegisterFarmer(Entity, self.Actor)
        print(f"Farmer registered. Farmer ID: {RecordID}")

    def _RegisterPlot(self):
        Entity = Plot(
            FarmerID=self._Integer("Farmer ID: "),
            PlotName=self._Text("Plot name: "),
            Location=self._Text("Location: "),
            AreaAcres=self._Decimal("Area (acres): "),
            SoilType=self._Text("Soil type: "),
        )
        RecordID = self.Service.RegisterPlot(Entity, self.Actor)
        print(f"Plot registered. Plot ID: {RecordID}")

    def _RegisterCrop(self):
        Entity = Crop(
            CropName=self._Text("Crop name: "),
            Variety=self._Text("Variety: "),
            DurationDays=self._Integer("Crop duration (days): "),
        )
        RecordID = self.Service.RegisterCrop(Entity, self.Actor)
        print(f"Crop registered. Crop ID: {RecordID}")

    def _PlanCropCycle(self):
        PlotID = self._Integer("Plot ID: ")
        CropID = self._Integer("Crop ID: ")
        StartDate = self._Date("Start date (YYYY-MM-DD): ")
        HarvestDate = self._Date(
            "Expected harvest date (YYYY-MM-DD): "
        )
        RecordID = self.Service.PlanCropCycle(
            PlotID, CropID, StartDate, HarvestDate, self.Actor
        )
        print(f"Crop cycle planned. Cycle ID: {RecordID}")

    def _SowCropCycle(self):
        CycleID = self._Integer("Crop cycle ID: ")
        self.Service.SowCropCycle(CycleID, self.Actor)
        print("Crop cycle moved to Sown.")

    def _LogInputUsage(self):
        Entity = InputUsage(
            CycleID=self._Integer("Crop cycle ID: "),
            InputID=self._Integer("Input ID: "),
            Quantity=self._Decimal("Quantity used: "),
            Cost=self._Decimal("Total input cost: ", AllowZero=True),
            UsageDate=self._Date("Usage date (YYYY-MM-DD): "),
        )
        RecordID = self.Service.LogInputUsage(Entity, self.Actor)
        print(f"Input usage recorded. Usage ID: {RecordID}")

    def _RecordHarvest(self):
        CycleID = self._Integer("Crop cycle ID: ")
        Quantity = self._Decimal("Harvested quantity: ")
        HarvestDate = self._Date("Actual harvest date (YYYY-MM-DD): ")
        self.Service.RecordHarvest(
            CycleID, Quantity, HarvestDate, self.Actor
        )
        print("Harvest recorded. Crop cycle moved to Harvested.")

    def _CreateProduceLot(self):
        Entity = ProduceLot(
            CycleID=self._Integer("Crop cycle ID: "),
            LotCode=self._Text("Unique lot code: "),
            Quantity=self._Decimal("Lot quantity: "),
            ReservePrice=self._Decimal("Reserve price per unit: "),
        )
        RecordID = self.Service.CreateProduceLot(Entity, self.Actor)
        print(f"Produce lot created. Lot ID: {RecordID}")

    def _RegisterBuyer(self):
        Entity = Buyer(
            Name=self._Text("Buyer name: "),
            Phone=self._Text("Phone: "),
            Email=self._Text("Email: "),
            Address=self._Text("Address: "),
        )
        RecordID = self.Service.RegisterBuyer(Entity, self.Actor)
        print(f"Buyer registered. Buyer ID: {RecordID}")

    def _RecordSale(self):
        Entity = Sale(
            LotID=self._Integer("Lot ID: "),
            BuyerID=self._Integer("Buyer ID: "),
            Quantity=self._Decimal("Quantity sold: "),
            SalePrice=self._Decimal("Sale price per unit: "),
        )
        RecordID = self.Service.RecordSale(Entity, self.Actor)
        print(f"Sale recorded. Sale ID: {RecordID}")

    def _ShowProfit(self):
        CycleID = self._Integer("Crop cycle ID: ")
        Result = self.Service.GetCropCycleProfit(CycleID)
        self._PrintRecords([Result])

    def _Reports(self):
        print("\nREPORTS")
        print("1. Yield per acre per crop")
        print("2. Cost versus revenue per crop cycle")
        print("3. Most profitable crops")
        Choice = input("Select report: ").strip()

        Reports = {
            "1": self.Service.ReportYieldPerAcre,
            "2": self.Service.ReportCostVsRevenue,
            "3": self.Service.ReportMostProfitableCrops,
        }
        Report = Reports.get(Choice)
        if Report is None:
            print("Invalid report choice.")
            return
        self._PrintRecords(Report())

    def _ViewRecords(self):
        print("\n1. Farmers  2. Plots  3. Crops  4. Crop cycles")
        print("5. Buyers   6. Produce lots  7. Inputs  8. Sales")
        Choices = {
            "1": "farmers",
            "2": "plots",
            "3": "crops",
            "4": "crop_cycles",
            "5": "buyers",
            "6": "produce_lots",
            "7": "inputs",
            "8": "sales",
        }
        Choice = input("Select record type: ").strip()
        if Choice not in Choices:
            print("Invalid record type.")
            return
        self._PrintRecords(self.Service.Lis0tRecords(Choices[Choice]))

    def _ActivityLogs(self):
        print("\nACTIVITY LOG")
        print("1. Recent logs")
        print("2. Search by related record ID")
        print("3. Search by date range")
        print("4. Count by operation type")
        Choice = input("Select activity-log option: ").strip()

        if Choice == "1":
            Records = self.Service.GetRecentActivityLogs()
        elif Choice == "2":
            RecordID = self._Integer("Related record ID: ")
            Records = self.Service.GetActivityLogsByRecordID(RecordID)
        elif Choice == "3":
            StartDate = self._Date("Start date (YYYY-MM-DD): ")
            EndDate = self._Date("End date (YYYY-MM-DD): ")
            Records = self.Service.GetActivityLogsByDateRange(
                StartDate, EndDate
            )
        elif Choice == "4":
            Records = self.Service.GetActivityCounts()
        else:
            print("Invalid activity-log option.")
            return
        self._PrintRecords(Records)

    def Run(self):
        Actions = {
            "1": self._RegisterFarmer,
            "2": self._RegisterPlot,
            "3": self._RegisterCrop,
            "4": self._PlanCropCycle,
            "5": self._SowCropCycle,
            "6": self._LogInputUsage,
            "7": self._RecordHarvest,
            "8": self._CreateProduceLot,
            "9": self._RegisterBuyer,
            "10": self._RecordSale,
            "11": self._ShowProfit,
            "12": self._Reports,
            "13": self._ViewRecords,
            "14": self._ActivityLogs,
        }

        try:
            while True:
                self._ShowMenu()
                Choice = input("Enter your choice: ").strip()
                if Choice == "0":
                    print("Exiting AgriTech. Goodbye.")
                    break

                Action = Actions.get(Choice)
                if Action is None:
                    print("Invalid menu choice. Enter a number from 0 to 14.")
                    continue

                try:
                    Action()
                    if self.Service.LastAuditWarning:
                        print(
                            "WARNING: " + self.Service.LastAuditWarning
                        )
                except (AgriTechException, ValueError) as Exc:
                    print(f"Operation could not be completed: {Exc}")
                except Exception as Exc:
                    print(
                        "Unexpected error. The menu is still available:",
                        Exc,
                    )
        finally:
            DBConnUtil.CloseConnection()
            MongoConnUtil.CloseClient()

    @staticmethod
    def Main():
        try:
            MainModule().Run()
        except AgriTechException as Exc:
            print(f"Startup error: {Exc}")


def main():
    MainModule.Main()


if __name__ == "__main__":
    main()
