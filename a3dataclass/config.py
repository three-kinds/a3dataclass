class Config:
    DateFormat = "%Y-%m-%d"
    DateTimeFormat = "%Y-%m-%dT%H:%M:%S.%f"
    # When True, DateTimeField serializes datetimes as UTC RFC 3339 strings with a
    # "Z" suffix (naive datetimes are treated as UTC) and parses ISO 8601 strings
    # with timezone offsets via datetime.fromisoformat, normalizing aware values to UTC.
    DateTimeUTC = False
