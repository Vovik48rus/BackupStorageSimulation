from typing import TypeVar, Type
from Backup.BackupABC import BackupABC
from TimeChanges import TimeChanges

T = TypeVar("T", bound=BackupABC)

class Scavenger[T]:
    def __init__(self, backup_cls: Type[T], live_time: int):
        self.backup_cls = backup_cls
        self.live_time = live_time

    def alive_backups(self, backups: list[TimeChanges], current_time: int):
        alive_backups = []

        for tch in backups:
            if tch.backup is not None:
                create_time = tch.backup.create_time

                if isinstance(tch.backup, self.backup_cls) and create_time + self.live_time >= current_time:
                    alive_backups.append(tch)
                elif not isinstance(tch.backup, self.backup_cls):
                    alive_backups.append(tch)
            # else:
            #     alive_backups.append(tch)

        return alive_backups
