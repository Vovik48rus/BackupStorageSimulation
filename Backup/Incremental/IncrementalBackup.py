from Backup.BackupABC import BackupABC
from Backup.BackupData import BackupData


class IncrementalBackup(BackupABC):
    def __init__(self, backup_data: BackupData):
        super().__init__(backup_data)
        backup_tch = None
        for tch in backup_data.backups[::-1]:
            if tch.backup is not None:
                backup_tch = tch
                break
        start_size = 0
        if backup_tch is not None:
            start_size = backup_tch.all_data

        self.size = backup_data.all_data - start_size
