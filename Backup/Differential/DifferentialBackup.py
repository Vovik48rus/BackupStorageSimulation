from Backup.BackupABC import BackupABC
from Backup.BackupData import BackupData
from Backup.Full.FullBackup import FullBackup


class DifferentialBackup(BackupABC):
    def __init__(self, backup_data: BackupData):
        super().__init__(backup_data)
        fullBackup = None
        for tch in backup_data.backups[::-1]:
            if isinstance(tch.backup, FullBackup):
                fullBackup = tch.backup
                break
        start_size = 0
        if fullBackup is not None:
            start_size = fullBackup.size

        self.size = backup_data.all_data - start_size
