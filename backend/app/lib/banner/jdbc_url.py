import re

JDBC_PREFIX = "jdbc:oracle:thin:@"
SID_FORMAT = re.compile(r"^([^/:()]+):(\d+):([^/:()]+)$")


def dsn_from_jdbc_url(jdbc_url):
    """Turns the JDBC URL used in DBeaver into a python-oracledb connect string.

    Encryption and checksum settings come from backend/oracle/sqlnet.ora, so JDBC
    properties after a "?" are dropped.
    """
    text = str(jdbc_url or "").strip()

    if not text.lower().startswith(JDBC_PREFIX):
        raise ValueError(f"ORACLE_JDBC_URL must start with {JDBC_PREFIX}")

    target = text[len(JDBC_PREFIX):]

    if target.startswith("("):
        return target

    target = target.split("?", 1)[0]
    sid_match = SID_FORMAT.match(target)

    if sid_match:
        host, port, sid = sid_match.groups()

        return (
            f"(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST={host})(PORT={port}))"
            f"(CONNECT_DATA=(SID={sid})))"
        )

    return target.removeprefix("//")
