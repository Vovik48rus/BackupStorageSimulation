from math import ceil
from Backup.BackupBuilder import BackupBuilder
from Backup.BackupData import BackupData
from Backup.Differential.DifferentialBackup import DifferentialBackup
from Backup.Full.FullBackup import FullBackup
from Backup.Incremental.IncrementalBackup import IncrementalBackup
from Backup.Scavenger import Scavenger
from TimeChanges import TimeChanges

from rich.console import Console
from rich.table import Table


if __name__ == '__main__':
    monthly_growth_by_year = {
        1: 1137.5,
        2: 1252.0,
        3: 1378.0,
        4: 1516.0,
        5: 1668.0,
        6: 1668.0,
    }

    all_hours = 5 * 365 * 24
    full_builder = BackupBuilder(FullBackup, 28 * 24)
    differential_builder = BackupBuilder(DifferentialBackup, 7 * 24)
    incremental_builder = BackupBuilder(IncrementalBackup, 8)

    full_scavenger = Scavenger(FullBackup, 3*28*24)
    differential_scavenger = Scavenger(DifferentialBackup, 28 * 24)
    incremental_scavenger = Scavenger(IncrementalBackup, 14 * 24)

    builders = [full_builder, differential_builder, incremental_builder]
    backups: list[TimeChanges] = []

    dct_summ = {}

    for counter_hours in range(all_hours):
        year = ceil((counter_hours + 1) / (24 * 365))
        # print(counter_hours, all_hours)
        # print(year)

        backups = full_scavenger.alive_backups(backups, counter_hours + 1)
        backups = differential_scavenger.alive_backups(backups, counter_hours + 1)
        backups = incremental_scavenger.alive_backups(backups, counter_hours + 1)

        all_data = 0
        for i in range(year):
            all_data += monthly_growth_by_year[i + 1] * 12 * min(counter_hours - i * 365 * 24 + 1, 365 * 24) / (365 * 24)
            # print(all_data)

        need_backups = [builder.is_time_up(counter_hours + 1) for builder in builders]

        backup = None
        if True in need_backups:
            backup_inx = need_backups.index(True)
            backup_builder = builders[backup_inx]

            backup_data = BackupData()
            backup_data.create_time = counter_hours + 1
            backup_data.backups = backups
            backup_data.current_growth = monthly_growth_by_year[year]
            backup_data.all_data = all_data
            backup = backup_builder.take_backup(backup_data)

        ts = TimeChanges()
        ts.backup = backup
        ts.all_data = all_data
        backups.append(ts)
        # print(backups)

        dct_summ[counter_hours + 1] =  sum([tch.backup.size for tch in backups if tch.backup is not None])


    print(backups)

    console = Console()

    table = Table(title="Backup Storage Simulation")

    table.add_column("Час", justify="right")
    table.add_column("Локальный час", justify="right")
    table.add_column("День", justify="right")
    table.add_column("Год", justify="right")
    table.add_column("Тип бэкапа", justify="left")
    table.add_column("Размер бэкапа (GB)", justify="right")
    table.add_column("Объем данных (GB)", justify="right")

    for idx, backup in enumerate(backups):
        if backup.backup is not None:
            hour = backup.backup.create_time

            day = ceil((hour + 1) / 24)
            year = ceil(day / 365)

            local_hour = (hour + 1) - (day - 1) * 24
            local_day = day - (year - 1) * 365

            table.add_row(
                str(hour + 1),
                str(local_hour),
                str(local_day),
                str(year),
                backup.backup.__class__.__name__,
                f"{backup.backup.size:.2f}",
                f"{backup.all_data:.2f}",
            )

    console.print(table)

    dct = {}
    for year in range(1, max(monthly_growth_by_year.keys())):
        dct[year] = dct_summ[year * 365 * 24]

    # Статистика по годам
    summary_table = Table(title="Статистика по годам")

    summary_table.add_column("Год", justify="right")
    summary_table.add_column("Суммарный объем бэкапов (TB)", justify="right")

    for key, value in dct.items():
        summary_table.add_row(
            str(key),
            f"{value / 1024:.2f}"
        )

    console.print(summary_table)

    # Почасовая статистика занимаемого места
    storage_table = Table(title="Требуемое место в хранилище")

    storage_table.add_column("Час", justify="right")
    storage_table.add_column("День", justify="right")
    storage_table.add_column("Год", justify="right")
    storage_table.add_column("Занято места (TB)", justify="right")

    for key, value in dct_summ.items():
        if key % (24 * 30) == 0:
            hour = key
            day = ceil((hour + 1) / 24)
            year = ceil(day / 365)

            local_hour = (hour + 1) - (day - 1) * 24
            local_day = day - (year - 1) * 365

            storage_table.add_row(
                str(local_hour),
                str(local_day),
                str(year),
                f"{value / 1024:.2f}"
            )

    console.print(storage_table)

    import matplotlib.pyplot as plt
    from datetime import datetime, timedelta
    import matplotlib.dates as mdates

    # Начальная дата симуляции
    start_date = datetime(2025, 1, 1)

    # Ось X — реальные даты
    x = [
        start_date + timedelta(hours=hour)
        for hour in dct_summ.keys()
    ]

    # Ось Y — объем в TB
    y = [
        value / 1024
        for value in dct_summ.values()
    ]

    plt.figure(figsize=(16, 8))

    plt.plot(x, y)

    plt.xlabel("Дата")
    plt.ylabel("Требуемое место (TB)")
    plt.title("Рост требуемого места для резервных копий")

    # Больше подписей по X
    ax = plt.gca()

    # Основные метки — каждый месяц
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))

    # Формат даты
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))

    # Дополнительная сетка по неделям
    ax.xaxis.set_minor_locator(mdates.WeekdayLocator())

    plt.grid(True)

    # Поворот подписей
    # plt.xticks(rotation=45)

    plt.tight_layout()
    plt.show()

