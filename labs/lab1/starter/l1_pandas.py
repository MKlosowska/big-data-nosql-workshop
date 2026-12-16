import pandas as pd
from common import files, date_range, ZONES, COLUMNS


def query(n):

    # Wczytanie danych z wybranych miesięcy
    df = pd.concat(
        [pd.read_parquet(p, columns=COLUMNS) for p in files(n)],
        ignore_index=True
    )

    # Określenie przedziału dat
    start, end = date_range(n)

    # Filtrowanie danych
    df = df[
        (df["fare_amount"] > 0) &
        (df["trip_distance"] > 0) &
        (df["tpep_pickup_datetime"] >= start) &
        (df["tpep_pickup_datetime"] < end)
    ]

    # Wczytanie tabeli stref
    zones = pd.read_csv(ZONES)

    # Połączenie tabel
    df = df.merge(
        zones[["LocationID", "Borough"]],
        left_on="PULocationID",
        right_on="LocationID"
    )

    # Wyodrębnienie godziny odbioru
    df["hour"] = df["tpep_pickup_datetime"].dt.hour

    # Grupowanie i obliczanie statystyk
    result = df.groupby(["Borough", "hour"], as_index=False).agg(
        trips=("fare_amount", "count"),
        avg_fare=("fare_amount", "mean")
    )

    # Sortowanie wyników
    result = result.sort_values(["Borough", "hour"])

    return result.reset_index(drop=True)