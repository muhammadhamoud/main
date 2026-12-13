# MySQL through PyMySQL (pure Python, no compiler needed on cPanel). Django's MySQL backend expects mysqlclient,
# so PyMySQL stands in for it and reports a version Django accepts. Without PyMySQL installed (SQLite or
# PostgreSQL), nothing happens here.
try:
    import pymysql
except ImportError:
    pymysql = None

if pymysql is not None:
    pymysql.version_info = (2, 2, 1, "final", 0)
    pymysql.__version__ = "2.2.1"
    pymysql.install_as_MySQLdb()
