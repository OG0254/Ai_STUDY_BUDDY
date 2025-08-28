import os, mysql.connector, pathlib

def get_conn():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "db"),
        user=os.getenv("DB_USER", "study"),
        password=os.getenv("DB_PASS", "study_pw"),
        database=os.getenv("DB_NAME", "studybuddy"),
        auth_plugin=os.getenv("DB_AUTH_PLUGIN","mysql_native_password")
    )

def init_db():
    sql_path = pathlib.Path(__file__).with_name("models.sql")
    ddl = sql_path.read_text(encoding="utf-8")
    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST", "db"),
        user=os.getenv("DB_USER", "study"),
        password=os.getenv("DB_PASS", "study_pw")
    )
    cur = conn.cursor()
    cur.execute(f"CREATE DATABASE IF NOT EXISTS {os.getenv('DB_NAME','studybuddy')}")
    cur.close(); conn.close()

    conn = get_conn(); cur = conn.cursor()
    for statement in [s.strip() for s in ddl.split(";") if s.strip()]:
        cur.execute(statement)
    conn.commit(); cur.close(); conn.close()
