import polars as pl
import pandas as pd
from common import files, date_range, ZONES, COLUMNS


def query(n):

    # Wczytanie danych z wybranych miesięcy
    df = pl.scan_parquet(files(n)).select(COLUMNS)

    # Określenie przedziału dat
    start, end = date_range(n)
    start = pd.Timestamp(start).to_pydatetime()
    end = pd.Timestamp(end).to_pydatetime()

    # Filtrowanie danych
    df = df.filter(
        (pl.col("fare_amount") > 0) &
        (pl.col("trip_distance") > 0) &
        (pl.col("tpep_pickup_datetime") >= start) &
        (pl.col("tpep_pickup_datetime") < end)
    )

    # Wczytanie tabeli stref
    zones = pl.scan_csv(ZONES).select(["LocationID", "Borough"])

    # Ujednolicenie typów danych kluczy
    df = df.with_columns(pl.col("PULocationID").cast(pl.Int64))
    zones = zones.with_columns(pl.col("LocationID").cast(pl.Int64))

    # Połączenie tabel
    df = df.join(
        zones,
        left_on="PULocationID",
        right_on="LocationID",
        how="inner"
    )

    # Wyodrębnienie godziny odbioru
    df = df.with_columns(
        pl.col("tpep_pickup_datetime").dt.hour().alias("hour")
    )

    # Grupowanie i obliczanie statystyk
    result = df.group_by(["Borough", "hour"]).agg(
        pl.len().alias("trips"),
        pl.col("fare_amount").mean().alias("avg_fare")
    )

    # Sortowanie wyników
    result = result.sort(["Borough", "hour"])

    # Wykonanie zapytania i konwersja do pandas
    return result.collect().to_pandas()