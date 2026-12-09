"""Centralized exception hierarchy for the VitalWatch application."""

from exception.VitalWatchException import VitalWatchException
from exception.DatabaseConnectionException import DatabaseConnectionException
from exception.MongoDBConnectionException import MongoDBConnectionException
from exception.MySQLConnectionException import MySQLConnectionException
from exception.ValidationException import ValidationException
from exception.PatientNotFoundException import PatientNotFoundException
from exception.DeviceNotFoundException import DeviceNotFoundException
from exception.DeviceOfflineException import DeviceOfflineException
from exception.AlertNotFoundException import AlertNotFoundException
from exception.DuplicateRecordException import DuplicateRecordException
from exception.MonitoringException import MonitoringException

__all__ = [
    "VitalWatchException",
    "DatabaseConnectionException",
    "MongoDBConnectionException",
    "MySQLConnectionException",
    "ValidationException",
    "PatientNotFoundException",
    "DeviceNotFoundException",
    "DeviceOfflineException",
    "AlertNotFoundException",
    "DuplicateRecordException",
    "MonitoringException",
]
