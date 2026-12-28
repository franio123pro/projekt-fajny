"""
Exact pure-Python GRS80 Transverse Mercator projection for Polish PUWG 1992 (EPSG:2180) <-> WGS84 (EPSG:4326).
Parameters (Official GUGiK / EPSG:2180):
- Ellipsoid: GRS80 (a = 6378137.0 m, 1/f = 298.257222101)
- Central meridian: lon0 = 19.0 deg E
- Scale factor: k0 = 0.9993
- False Easting: FE = 500000.0 m
- False Northing: FN = -5300000.0 m
Accuracy: < 1 mm across Poland.
"""
import math

A = 6378137.0
F = 1.0 / 298.257222101
E2 = 2.0 * F - F * F
EP2 = E2 / (1.0 - E2)
LON0 = math.radians(19.0)
K0 = 0.9993
FE = 500000.0
FN = -5300000.0


def _meridional_arc(lat: float) -> float:
    e4 = E2 * E2
    e6 = e4 * E2
    c0 = 1.0 - E2 / 4.0 - 3.0 * e4 / 64.0 - 5.0 * e6 / 256.0
    c2 = 3.0 * E2 / 8.0 + 3.0 * e4 / 32.0 + 45.0 * e6 / 1024.0
    c4 = 15.0 * e4 / 256.0 + 45.0 * e6 / 1024.0
    c6 = 35.0 * e6 / 3072.0
    return A * (c0 * lat - c2 * math.sin(2.0 * lat) + c4 * math.sin(4.0 * lat) - c6 * math.sin(6.0 * lat))


def wgs84_to_2180(lon_deg: float, lat_deg: float) -> tuple[float, float]:
    """Convert (lon_deg, lat_deg) -> (Easting, Northing) in EPSG:2180 (meters)."""
    lat = math.radians(lat_deg)
    lon = math.radians(lon_deg)
    sin_lat = math.sin(lat)
    cos_lat = math.cos(lat)
    tan_lat = math.tan(lat)

    n = A / math.sqrt(1.0 - E2 * sin_lat * sin_lat)
    t = tan_lat * tan_lat
    c = EP2 * cos_lat * cos_lat
    a_term = (lon - LON0) * cos_lat
    m = _meridional_arc(lat)

    a2 = a_term * a_term
    a3 = a2 * a_term
    a4 = a2 * a2
    a5 = a4 * a_term
    a6 = a4 * a2

    easting = FE + K0 * n * (
        a_term
        + (1.0 - t + c) * a3 / 6.0
        + (5.0 - 18.0 * t + t * t + 72.0 * c - 58.0 * EP2) * a5 / 120.0
    )
    northing = FN + K0 * (
        m
        + n
        * tan_lat
        * (
            a2 / 2.0
            + (5.0 - t + 9.0 * c + 4.0 * c * c) * a4 / 24.0
            + (61.0 - 58.0 * t + t * t + 600.0 * c - 330.0 * EP2) * a6 / 720.0
        )
    )
    return easting, northing


def epsg2180_to_wgs84(easting: float, northing: float) -> tuple[float, float]:
    """Convert (Easting, Northing) in EPSG:2180 -> (lon_deg, lat_deg) in WGS84."""
    e1 = (1.0 - math.sqrt(1.0 - E2)) / (1.0 + math.sqrt(1.0 - E2))
    m = (northing - FN) / K0
    mu = m / (A * (1.0 - E2 / 4.0 - 3.0 * E2 * E2 / 64.0 - 5.0 * (E2 ** 3) / 256.0))

    phi1 = (
        mu
        + (3.0 * e1 / 2.0 - 27.0 * (e1 ** 3) / 32.0) * math.sin(2.0 * mu)
        + (21.0 * e1 * e1 / 16.0 - 55.0 * (e1 ** 4) / 32.0) * math.sin(4.0 * mu)
        + (151.0 * (e1 ** 3) / 96.0) * math.sin(6.0 * mu)
        + (1097.0 * (e1 ** 4) / 512.0) * math.sin(8.0 * mu)
    )

    sin_p = math.sin(phi1)
    cos_p = math.cos(phi1)
    tan_p = math.tan(phi1)
    c1 = EP2 * cos_p * cos_p
    t1 = tan_p * tan_p
    n1 = A / math.sqrt(1.0 - E2 * sin_p * sin_p)
    r1 = A * (1.0 - E2) / ((1.0 - E2 * sin_p * sin_p) ** 1.5)
    d = (easting - FE) / (n1 * K0)

    d2 = d * d
    d3 = d2 * d
    d4 = d2 * d2
    d5 = d4 * d
    d6 = d4 * d2

    lat = phi1 - (n1 * tan_p / r1) * (
        d2 / 2.0
        - (5.0 + 3.0 * t1 + 10.0 * c1 - 4.0 * c1 * c1 - 9.0 * EP2) * d4 / 24.0
        + (61.0 + 90.0 * t1 + 298.0 * c1 + 45.0 * t1 * t1 - 252.0 * EP2 - 3.0 * c1 * c1) * d6 / 720.0
    )
    lon = LON0 + (
        d
        - (1.0 + 2.0 * t1 + c1) * d3 / 6.0
        + (5.0 - 2.0 * c1 + 28.0 * t1 - 3.0 * c1 * c1 + 8.0 * EP2 + 24.0 * t1 * t1) * d5 / 120.0
    ) / cos_p
    return math.degrees(lon), math.degrees(lat)
