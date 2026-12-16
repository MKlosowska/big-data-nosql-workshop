import duckdb
from common import files, date_range, ZONES


def query(n):

    # Określenie przedziału dat
    start, end = date_range(n)

    # Ścieżki do plików
    paths = [str(p) for p in files(n)]

    # Utworzenie połączenia z DuckDB
    con = duckdb.connect()

    # Wykonanie zapytania SQL
    result = con.execute("""
        SELECT
            z.Borough,
            HOUR(t.tpep_pickup_datetime) AS hour,
            COUNT(*) AS trips,
            AVG(t.fare_amount) AS avg_fare

        FROM read_parquet(?) AS t

        INNER JOIN read_csv_auto(?) AS z
            ON t.PULocationID = z.LocationID

        WHERE t.fare_amount > 0
            AND t.trip_distance > 0
            AND t.tpep_pickup_datetime >= CAST(? AS TIMESTAMP)
            AND t.tpep_pickup_datetime < CAST(? AS TIMESTAMP)

        GROUP BY z.Borough, hour
        ORDER BY z.Borough, hour

    """, [paths, str(ZONES), start, end]).df()

    # Zamknięcie połączenia
    con.close()

    return result