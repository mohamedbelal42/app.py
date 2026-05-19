import os
import time
from flask import Flask
import psycopg2

app = Flask(__name__)

def get_db_connection():
    retries = 5
    while True:
        try:
            print("=== محاولة الاتصال بقاعدة البيانات... ===")
            conn = psycopg2.connect(
                host=os.environ.get('DB_HOST', 'localhost'),
                database=os.environ.get('DB_NAME', 'mydb'),
                user=os.environ.get('DB_USER', 'myuser'),
                password=os.environ.get('DB_PASSWORD', 'mypassword')
            )
            print("=== تم الاتصال بنجاح! ===")
            return conn
        except psycopg2.OperationalError as e:
            if retries == 0:
                print("=== فشل الاتصال نهائياً! ===")
                raise e
            retries -= 1
            print("=== الداتا بيز لسه مش جاهزة، هحاول تاني كمان ثانيتين... ===")
            time.sleep(2)

def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    # إنشاء الجدول لو مش موجود
    cur.execute('CREATE TABLE IF NOT EXISTS visits (count integer);')
    # تشييك لو الجدول فاضي عشان نضع أول قيمة
    cur.execute('SELECT COUNT(*) FROM visits;')
    if cur.fetchone()[0] == 0:
        cur.execute('INSERT INTO visits (count) VALUES (0);')
    conn.commit()
    cur.close()
    conn.close()
    print("=== تم تجهيز الجدول بنجاح ===")

@app.route('/')
def hello():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        
        # زيادة العداد
        cur.execute('UPDATE visits SET count = count + 1;')
        conn.commit()
        
        # قراءة القيمة
        cur.execute('SELECT count FROM visits;')
        visits_count = cur.fetchone()[0]
        
        cur.close()
        conn.close()
        return f"<h1>أهلاً بك في موقعي على السيرفر!</h1><p>عدد زيارات الموقع حتى الآن: {visits_count}</p>"
    except Exception as error:
        return f"<h1>حدث خطأ أثناء الاتصال بالداتا بيز:</h1><p>{str(error)}</p>"

if __name__ == "__main__":
    # الانتظار في البداية لضمان قيام الحاوية الأخرى
    time.sleep(3)
    init_db()
    app.run(host="0.0.0.0", port=5000)