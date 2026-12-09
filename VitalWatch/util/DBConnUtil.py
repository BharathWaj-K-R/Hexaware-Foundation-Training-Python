from util.PropertyUtil import PropertyUtil
from exception.DatabaseConnectionException import DatabaseConnectionException


class DBConnUtil:
    @staticmethod
    def get_connection():
        config = PropertyUtil.GetMySQLConfig()
        if not config["password"]:
            raise DatabaseConnectionException("MYSQL_PASSWORD is missing in the .env file.")
        try:
            import mysql.connector
            return mysql.connector.connect(**config)
        except ImportError as exc:
            raise DatabaseConnectionException(
                "mysql-connector-python is not installed. Run: py -m pip install -r requirements.txt"
            ) from exc
        except Exception as exc:
            raise DatabaseConnectionException(f"MySQL connection failed: {exc}") from exc

    @staticmethod
    def TestConnection():
        connection = DBConnUtil.get_connection()
        try:
            cursor = connection.cursor()
            cursor.execute("SELECT 1")
            cursor.fetchone()
            cursor.close()
            return True
        finally:
            connection.close()

    GetConnection = get_connection
