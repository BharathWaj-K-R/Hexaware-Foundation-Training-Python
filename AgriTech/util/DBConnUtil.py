from threading import RLock

from exception import DatabaseConnectionException
from util.PropertyUtil import PropertyUtil


class DBConnUtil:

    Connection = None
    _Lock = RLock()

    @classmethod
    def GetConnection(cls, Properties=None):
        with cls._Lock:
            if cls.Connection is not None:
                try:
                    Cursor = cls.Connection.cursor()
                    try:
                        Cursor.execute("SELECT 1")
                        Cursor.fetchone()
                    finally:
                        Cursor.close()
                    return cls.Connection
                except Exception:
                    try:
                        cls.Connection.close()
                    except Exception:
                        pass
                    cls.Connection = None

            Settings = Properties or PropertyUtil()
            ConnectionString = Settings.GetConnectionString()

            try:
                import pyodbc
            except ImportError as Exc:
                raise DatabaseConnectionException(
                    "pyodbc is not installed. Run pip install -r "
                    "requirements.txt."
                ) from Exc

            try:
                cls.Connection = pyodbc.connect(
                    ConnectionString, timeout=5, autocommit=False
                )
            except Exception as Exc:
                cls.Connection = None
                raise DatabaseConnectionException(
                    f"Could not connect to SQL Server: {Exc}"
                ) from Exc
            return cls.Connection

    @classmethod
    def CloseConnection(cls):
        with cls._Lock:
            if cls.Connection is not None:
                try:
                    cls.Connection.close()
                finally:
                    cls.Connection = None
