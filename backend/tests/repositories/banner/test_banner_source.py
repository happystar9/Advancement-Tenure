import oracledb
import pytest

from app.errors import HttpError
from app.repositories.banner import banner_source

SECRET_DETAIL = "ORA-12541: no listener at host banner-db.internal port 1521"


@pytest.fixture
def configured(monkeypatch):
    monkeypatch.setenv("ORACLE_USERNAME", "reader")
    monkeypatch.setenv("ORACLE_PASSWORD", "pw")
    monkeypatch.setenv("ORACLE_JDBC_URL", "jdbc:oracle:thin:@host:1521:SID")
    monkeypatch.setattr(banner_source, "_start_thick_client", lambda: None)


def test_oracle_errors_do_not_reach_the_user(configured, monkeypatch):
    def fail_connect(**_settings):
        raise oracledb.DatabaseError(SECRET_DETAIL)

    monkeypatch.setattr(banner_source.oracledb, "connect", fail_connect)

    with pytest.raises(HttpError) as raised:
        banner_source._read_banner("SELECT 1 FROM dual")

    assert raised.value.status_code == 502
    assert str(raised.value) == banner_source.BANNER_UNREACHABLE
    assert "ORA-" not in str(raised.value)


def test_bad_jdbc_url_gives_generic_message(monkeypatch):
    monkeypatch.setenv("ORACLE_USERNAME", "reader")
    monkeypatch.setenv("ORACLE_PASSWORD", "pw")
    monkeypatch.setenv("ORACLE_JDBC_URL", "postgres://banner-db.internal")

    with pytest.raises(HttpError) as raised:
        banner_source._connection_settings()

    assert raised.value.status_code == 503
    assert str(raised.value) == banner_source.BANNER_NOT_SET_UP


def test_missing_settings_gives_generic_message(monkeypatch):
    for name in ("ORACLE_USERNAME", "ORACLE_PASSWORD", "ORACLE_JDBC_URL"):
        monkeypatch.delenv(name, raising=False)

    with pytest.raises(HttpError) as raised:
        banner_source._connection_settings()

    assert str(raised.value) == banner_source.BANNER_NOT_SET_UP


def test_faculty_pull_leaves_out_adjunct_and_out_of_state_adjunct_employees():
    sql = banner_source.BANNER_FACULTY_SQL

    assert "NVL(REPLACE(LOWER(TRIM(ec.ptrecls_long_desc)), '-', ' '), ' ')" in sql
    assert "NOT IN ('adjunct employees', 'out of state adjunct employees')" in sql


def test_faculty_pull_leaves_out_blank_and_ineligible_tracks_except_chairs_and_deans():
    where = banner_source.BANNER_FACULTY_SQL.split("WHERE f.rn = 1", 1)[1]

    assert "NVL(LOWER(TRIM(tn.ptrtenr_desc)), 'ineligible') <> 'ineligible'" in where
    assert "OR jo.is_chair = 'Y'" in where
    assert "OR jo.is_dean = 'Y'" in where


def test_faculty_pull_leaves_out_early_retirees_provost_and_president_titles():
    sql = banner_source.BANNER_FACULTY_SQL
    where = sql.split("WHERE f.rn = 1", 1)[1]

    assert r"'(^|,)\s*(Early\s+Retirees?|Provost|President)\s*(,|$)'" in sql
    assert "AND NVL(jo.has_excluded_title, 'N') = 'N'" in where
