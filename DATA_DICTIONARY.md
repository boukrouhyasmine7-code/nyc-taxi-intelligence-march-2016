# Reading one taxi record
The historical CSV has 19 columns. IDs and flags are labels even when read as numbers. For code meanings consult the [TLC data dictionaries](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page). The profile reports the observed physical types, ranges, missing percentages and descriptive statistics.
  
|Field|Unit or meaning|Analytical role|
|---|---|---|
|VendorID|Technology provider code|Source mix and quality checks|
|tpep_pickup_datetime|Local New York wall time when meter engaged|Study month, hourly demand, time basket|
|tpep_dropoff_datetime|Local New York wall time when meter disengaged|Trip duration|
|passenger_count|Driver-reported people|Solo or group basket|
|trip_distance|Metered miles|Mean distance and distance band|
|pickup_longitude|Degrees east, negative west|Hotspot east–west position|
|pickup_latitude|Degrees north|Hotspot north–south position|
|RatecodeID|Final rate code|Audit pricing categories|
|store_and_fwd_flag|Whether trip was held locally before transmission|Transmission quality context|
|dropoff_longitude|Degrees east|Endpoint validity audit|
|dropoff_latitude|Degrees north|Endpoint validity audit|
|payment_type|Payment code, 1 card and 2 cash|Payment basket|
|fare_amount|USD, metered fare component|Signed base-fare totals and means|
|extra|USD, extras and surcharges|Charge composition|
|mta_tax|USD, MTA tax|Charge composition|
|tip_amount|USD, recorded tip; cash gratuities generally absent|Reporting limitation|
|tolls_amount|USD, tolls|Charge composition|
|improvement_surcharge|USD, improvement surcharge|Charge composition|
|total_amount|USD, recorded total charged|Signed gross charges, includes components above|
  
**Derived units.** Elapsed minutes use both timestamp offsets. In March 2016 New York skipped 02:00–02:59 on the 13th. Nonexistent pickup times are counted separately. A nonexistent drop-off excludes the row from duration calculations only. Geographic calculations treat coordinates as WGS84-compatible decimal degrees and use a spherical Earth approximation. A local rectangle is a study window, not the city boundary. One trip has one basket. A forecast observation is one local hour. A weather observation is one station-day. Negative monetary values are retained as signed entries. Mileage and duration means use positive values with separate denominators; this choice excludes zero-distance records from the movement statistic but preserves their pickup counts.

