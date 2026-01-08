from datasketch import HyperLogLog
import json
import timeit
from rich.table import Table as RichTable
from rich.console import Console

file_path = "lms-stage-access.log"


def hll_count():
    hll = HyperLogLog(p=12)
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                data = json.loads(line)
                ip = data.get("remote_addr")
                if ip:
                    hll.update(ip.encode("utf-8"))
            except json.JSONDecodeError:
                continue
    return hll.count()


def set_count():
    ips = set()
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            try:
                data = json.loads(line)
                ip = data.get("remote_addr")
                if ip:
                    ips.add(
                        ip.encode("utf-8")
                    )  # додав encode("utf-8") щоб прирівняти витрати часу між алгоритмами
            except json.JSONDecodeError:
                continue
    return len(ips)


def test_algorithm_time(algorithm) -> tuple[int, float]:
    start_time = timeit.default_timer()
    result = algorithm()
    end_time = timeit.default_timer()
    return (result, end_time - start_time)


if __name__ == "__main__":
    rich_table = RichTable(title="Результати порівняння:")
    rich_table.add_column("", justify="left")
    rich_table.add_column("Точний підрахунок", justify="center")
    rich_table.add_column("HyperLogLog", justify="center")

    set_algorithm = test_algorithm_time(set_count)
    hll = test_algorithm_time(hll_count)
    rich_table.add_row("Унікальні елементи", f"{set_algorithm[0]:.2f}", f"{hll[0]:.2f}")
    rich_table.add_row(
        "Час виконання (сек.)", f"{set_algorithm[1]:.2f}", f"{hll[1]:.2f}"
    )

    console = Console()
    console.print(rich_table)

#                   Результати порівняння:
# ┏━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━┓
# ┃                      ┃ Точний підрахунок ┃ HyperLogLog ┃
# ┡━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━┩
# │ Унікальні елементи   │       28.00       │    28.10    │
# │ Час виконання (сек.) │       0.21        │    0.23     │
# └──────────────────────┴───────────────────┴─────────────┘
