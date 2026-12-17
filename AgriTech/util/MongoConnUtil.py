from threading import RLock

from exception import DatabaseConnectionException
from util.PropertyUtil import PropertyUtil


class MongoConnUtil:

    Client = None
    _Lock = RLock()

    @classmethod
    def GetDatabase(cls, Properties=None):
        with cls._Lock:
            if cls.Client is None:
                try:
                    from pymongo import MongoClient
                except ImportError as Exc:
                    raise DatabaseConnectionException(
                        "pymongo is not installed. Run pip install -r "
                        "requirements.txt."
                    ) from Exc

                Settings = Properties or PropertyUtil()
                MongoSettings = Settings.GetMongoSettings()
                try:
                    cls.Client = MongoClient(
                        MongoSettings["uri"],
                        serverSelectionTimeoutMS=5000,
                        tz_aware=True,
                    )
                    cls.Client.admin.command("ping")
                except Exception as Exc:
                    if cls.Client is not None:
                        cls.Client.close()
                    cls.Client = None
                    raise DatabaseConnectionException(
                        f"Could not connect to MongoDB: {Exc}"
                    ) from Exc

            Settings = Properties or PropertyUtil()
            MongoSettings = Settings.GetMongoSettings()
            return cls.Client[MongoSettings["database"]]

    @classmethod
    def CloseClient(cls):
        with cls._Lock:
            if cls.Client is not None:
                cls.Client.close()
                cls.Client = None
