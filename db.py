import oracledb

# Update these with your actual Oracle credentials
DB_USER = "MYDB11AM"
DB_PASSWORD = "MYDB11AM"
DB_HOST = "localhost"
DB_PORT = 1521
DB_SID = "orcl"

DSN = oracledb.makedsn(DB_HOST, DB_PORT, sid=DB_SID)


def get_connection():
    return oracledb.connect(user=DB_USER, password=DB_PASSWORD, dsn=DSN)


def log_prediction(data, source):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO air_quality_log
        (id, pm25, pm10, no2, co, temperature, humidity, aqi, category, source)
        VALUES (air_quality_seq.NEXTVAL, :1, :2, :3, :4, :5, :6, :7, :8, :9)
    """, (
        data['pm25'], data['pm10'], data['no2'], data['co'],
        data['temperature'], data['humidity'], data['aqi'],
        data['category'], source
    ))
    conn.commit()
    cursor.close()
    conn.close()


def get_history(limit=50):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM (
            SELECT pm25, pm10, no2, co, temperature, humidity, aqi, category, source, created_at
            FROM air_quality_log
            ORDER BY created_at DESC
        ) WHERE ROWNUM <= :1
    """, (limit,))
    rows = cursor.fetchall()
    columns = [col[0].lower() for col in cursor.description]
    cursor.close()
    conn.close()
    return [dict(zip(columns, row)) for row in rows]
