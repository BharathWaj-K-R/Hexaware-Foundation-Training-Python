from configparser import ConfigParser
from decimal import Decimal, InvalidOperation
from pathlib import Path

from exception import ConfigurationException


class PropertyUtil:

    def __init__(self, ConfigPath=None):
        DefaultPath = Path(__file__).resolve().parents[1] / "config.ini"
        self.ConfigPath = Path(ConfigPath or DefaultPath)
        self._Config = ConfigParser(interpolation=None)

        if not self.ConfigPath.exists():
            Example = self.ConfigPath.with_name("config.example.ini")
            raise ConfigurationException(
                f"Configuration file not found: {self.ConfigPath}. "
                f"Copy {Example.name} to config.ini and update values."
            )

        self._Config.read(self.ConfigPath, encoding="utf-8")
        RequiredSections = (
            "sql_server", "mongodb", "application", "finance"
        )
        for Section in RequiredSections:
            if not self._Config.has_section(Section):
                raise ConfigurationException(
                    f"Missing [{Section}] section in "
                    f"{self.ConfigPath.name}."
                )

    def GetSQLSettings(self):
        Section = self._Config["sql_server"]
        Required = ("driver", "server", "database")
        Missing = [
            Key for Key in Required
            if not Section.get(Key, "").strip()
        ]
        if Missing:
            raise ConfigurationException(
                "Missing SQL Server settings: " + ", ".join(Missing)
            )

        Port = Section.get("port", "").strip()
        if Port and not Port.isdigit():
            raise ConfigurationException(
                "SQL Server port must be a numeric value."
            )

        return {
            "driver": Section.get("driver").strip(),
            "server": Section.get("server").strip(),
            "database": Section.get("database").strip(),
            "username": Section.get("username", "").strip(),
            "password": Section.get("password", ""),
            "port": Port,
            "encrypt": Section.getboolean("encrypt", fallback=True),
            "trust_server_certificate": Section.getboolean(
                "trust_server_certificate", fallback=True
            ),
        }

    def GetMongoSettings(self):
        Section = self._Config["mongodb"]
        URI = Section.get("uri", "").strip()
        Database = Section.get("database", "").strip()
        if not URI or not Database:
            raise ConfigurationException(
                "MongoDB uri and database are required in [mongodb]."
            )
        return {
            "uri": URI,
            "database": Database,
            "collection": (
                Section.get("collection", "activity_log").strip()
                or "activity_log"
            ),
        }

    def GetActor(self):
        Actor = self._Config.get(
            "application", "actor", fallback="Admin"
        ).strip()
        return Actor or "Admin"

    def GetCommissionRate(self):
        RawRate = self._Config.get(
            "finance", "commission_rate", fallback="0.05"
        )
        try:
            Rate = Decimal(RawRate)
        except (InvalidOperation, TypeError, ValueError) as Exc:
            raise ConfigurationException(
                "commission_rate must be a decimal between 0 and 1."
            ) from Exc

        if not Rate.is_finite() or not Decimal("0") <= Rate <= Decimal("1"):
            raise ConfigurationException(
                "commission_rate must be between 0 and 1."
            )
        return Rate

    @staticmethod
    def _ODBCValue(Value):
        return "{" + str(Value).replace("}", "}}") + "}"

    def GetConnectionString(self):
        Settings = self.GetSQLSettings()
        Server = Settings["server"]
        if Settings["port"]:
            Server = f"{Server},{Settings['port']}"

        Parts = [
            f"DRIVER={self._ODBCValue(Settings['driver'])}",
            f"SERVER={self._ODBCValue(Server)}",
            f"DATABASE={self._ODBCValue(Settings['database'])}",
            "Encrypt=" + ("yes" if Settings["encrypt"] else "no"),
            "TrustServerCertificate=" + (
                "yes" if Settings["trust_server_certificate"] else "no"
            ),
        ]

        if Settings["username"]:
            Parts.extend([
                f"UID={self._ODBCValue(Settings['username'])}",
                f"PWD={self._ODBCValue(Settings['password'])}",
            ])
        else:
            Parts.append("Trusted_Connection=yes")
        return ";".join(Parts)
