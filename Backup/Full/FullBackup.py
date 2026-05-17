from Backup.BackupABC import BackupABC
from Backup.BackupData import BackupData


class FullBackup(BackupABC):
    def __init__(self, backup_data: BackupData):
        super().__init__(backup_data)
        self.size = backup_data.all_data

