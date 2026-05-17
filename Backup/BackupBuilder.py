from typing import TypeVar, Generic, Type
from Backup.BackupABC import BackupABC
from Backup.BackupData import BackupData

T = TypeVar("T", bound=BackupABC)

class BackupBuilder(Generic[T]):
    def __init__(self, backup_cls: Type[T], frequency_backup: int):
        self.backup_cls = backup_cls
        self.frequency_backup = frequency_backup

    def is_time_up(self, time: int):
        return time % self.frequency_backup == 0

    def take_backup(self, backupData: BackupData) -> T:
        backupData.frequency = self.frequency_backup
        return self.backup_cls(backupData)
