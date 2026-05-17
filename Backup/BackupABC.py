from abc import ABC

from Backup.BackupData import BackupData


class BackupABC:
    def __init__(self, backup_data: BackupData):
        self.size: float = None
        self.create_time = backup_data.create_time
