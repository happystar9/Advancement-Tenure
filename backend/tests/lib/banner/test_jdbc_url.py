import pytest

from app.lib.banner.jdbc_url import dsn_from_jdbc_url


def test_service_name_url_becomes_easy_connect():
    assert dsn_from_jdbc_url("jdbc:oracle:thin:@//db.example.edu:1521/PROD") == "db.example.edu:1521/PROD"


def test_descriptor_url_is_passed_through():
    descriptor = "(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST=db)(PORT=1521))(CONNECT_DATA=(SERVICE_NAME=PROD)))"

    assert dsn_from_jdbc_url(f"jdbc:oracle:thin:@{descriptor}") == descriptor


def test_sid_url_becomes_a_descriptor():
    assert dsn_from_jdbc_url("jdbc:oracle:thin:@db:1521:PROD") == (
        "(DESCRIPTION=(ADDRESS=(PROTOCOL=TCP)(HOST=db)(PORT=1521))(CONNECT_DATA=(SID=PROD)))"
    )


def test_jdbc_properties_are_dropped():
    url = "jdbc:oracle:thin:@//db:1521/PROD?oracle.net.encryption_client=REQUIRED"

    assert dsn_from_jdbc_url(url) == "db:1521/PROD"


def test_prefix_is_not_case_sensitive_and_spaces_are_trimmed():
    assert dsn_from_jdbc_url("  JDBC:ORACLE:THIN:@//db:1521/PROD  ") == "db:1521/PROD"


@pytest.mark.parametrize("value", [None, "", "db:1521/PROD", "jdbc:postgresql://db/app"])
def test_non_oracle_jdbc_urls_are_rejected(value):
    with pytest.raises(ValueError):
        dsn_from_jdbc_url(value)
