import socket
import threading
import json
import sqlite3
from datetime import datetime
import bcrypt
import logging
import os
from fastapi import FastAPI, Request
import uvicorn
HOST = "0.0.0.0"
PORT = 65432
app = FastAPI()

connn = sqlite3.connect("clinic_database.db")
CONN = sqlite3.connect("date_and_time.db", check_same_thread=False)
Conn = sqlite3.connect("animals.db", check_same_thread=False)
connn = sqlite3.connect("clinic_database.db", check_same_thread=False)
conn = sqlite3.connect("database.db", check_same_thread=False)

cursorr = connn.cursor()
cursorr.execute('''
    CREATE TABLE IF NOT EXISTS clinic_store (
        id TEXT PRIMARY KEY,
        item TEXT
    )
''')
cursorr.execute("SELECT item FROM clinic_store")
ROWS = cursorr.fetchall()
clinic = [ROW[0] for ROW in ROWS]
print(clinic)
connn.close()
def init_databases():
    c1 = conn.cursor()
    c1.execute("""
        CREATE TABLE IF NOT EXISTS users (
            login TEXT,
            paroly TEXT,
            registration TEXT
        )
    """)
    c1.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT NOT NULL,
            clinic TEXT NOT NULL,
            data TEXT NOT NULL,
            time TEXT NOT NULL
        )
    """)
    c1.execute("""
        CREATE TABLE IF NOT EXISTS clinics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    """)
    conn.commit()
    c1.close()

    c2 = CONN.cursor()
    c2.execute('''
        CREATE TABLE IF NOT EXISTS data_store (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            clinic TEXT NOT NULL,
            data TEXT NOT NULL,
            list_time TEXT NOT NULL
        )
    ''')
    CONN.commit()
    c2.close()

    c3 = Conn.cursor()
    c3.execute('''
        CREATE TABLE IF NOT EXISTS view_store (
            view TEXT PRIMARY KEY,
            tips TEXT
        )
    ''')
    Conn.commit()
    c3.close()

init_databases()

@app.get("/")
def health_check():
    return {"status": "Server is running"}

@app.post("/api")
async def handle_request(request: Request):
    cursor = conn.cursor()
    Cursor = CONN.cursor()
    CURSOR = Conn.cursor()
    
    try:
        request_data = await request.json()
        
        print("Отримано запит:", request_data.get("action"))
        
        pasword = False
        
        response_data = {"status": "is being executed"}
        
        login = request_data.get("login", "")
        parol = request_data.get("parol", "")
        action = request_data.get("action", "")

        if action == "registration":
            pasword = True
            cursor.execute("SELECT EXISTS(SELECT 1 FROM users WHERE login = ?)", (login,))
            if cursor.fetchone()[0] == 1:
                response_data = {
                    "status": "end",
                    "result": "False",
                    "message": "Такий користувач вже існує"
                }
            else:
                registration = ""
                salt = bcrypt.gensalt()
                info = {
                    "login": login,
                    "parol": bcrypt.hashpw(parol.encode("utf-8"), salt),
                    "registration": registration
                    }
                cursor.execute(
                     """INSERT INTO users (login, paroly, registration)
                    VALUES (:login, :parol, :registration)""",
                    info,
                    )
                conn.commit()
                response_data = {
                    "status": "end",
                    "result": "True"
                    }
                logging.info("користувача успішно додано")
                
        elif action == "LOG_IN":
            pasword = True
            cursor.execute("SELECT paroly FROM users WHERE login = ?", (login,))
            cursorFetchone = cursor.fetchone()
            if cursorFetchone:
                if bcrypt.checkpw(request_data.get("parol").encode("utf-8"), cursorFetchone[0]):
                    response_data = {
                        "status": "end",
                        "result": "True"
                        }
                    logging.info("Користувач успішно підтвердив свою особу")
                else:
                    response_data = {
                        "status": "end",
                        "result": "false",
                        "message": "Такий користувач вже існує"
                        }
            else:
                response_data = {
                    "status": "end",
                    "result": "false",
                    "message": "Такий користувач вже існує"
                    }
        if pasword:
            pass
        else:
            cursor.execute("SELECT paroly FROM users WHERE login = ?", (login,))
            cursorFetchone = cursor.fetchone()
            if cursorFetchone:
                if bcrypt.checkpw(request_data.get("parol").encode("utf-8"), cursorFetchone[0]):
                    pasword = True
                    logging.info("Особу користувача успішно підтверджено")
        if pasword:
            if action == "info_time":
                data = request_data.get("data")
                try:
                    datetime.strptime(data, "%Y-%m-%d (%A)")
                    print(request_data.get("clinic"))

                    cursor.execute("SELECT 1 FROM clinics WHERE name = ?", (request_data.get("clinic"),))
                    clinic_exists = cursor.fetchone()
                    if clinic_exists:
                        try:
                            Cursor.execute("SELECT list_time FROM data_store WHERE clinic = ? AND data = ?", (request_data.get("clinic"), request_data.get("data")),)
                            Row = Cursor.fetchone()
                            LIst = json.loads(Row[0]) if Row and Row[0] else []

                            Cursor.execute("SELECT 1 FROM data_store WHERE data = ? AND clinic = ? LIMIT 1", (request_data.get("data"), request_data.get("clinic")))
                            if Cursor.fetchone():
                                response_data = {
                                    "status": "end",
                                    "result": "True",
                                    "time": LIst
                                    }

                            else:
                                List = json.dumps([])
                                Cursor.execute(
                                    "INSERT INTO data_store (clinic, data, list_time) VALUES (?, ?, ?)",
                                    (request_data.get("clinic"), request_data.get("data"), List),
                                    )
                                    
                                    
                                CONN.commit()
                                response_data = {
                                    "status": "end",
                                    "result": "True",
                                    "time": []
                                    }

                        except sqlite3.OperationalError as e:
                            print(e)
                            if request_data.get("clinic") in clinic:
                                List = json.dumps([])
                                Cursor.execute(
                                    "INSERT INTO data_store (clinic, data, list_time) VALUES (?, ?, ?)",
                                    (request_data.get("clinic"), request_data.get("data"), List),
                                    )
                                    
                                    
                                CONN.commit()
                                response_data = {
                                    "status": "end",
                                    "result": "True",
                                    "time": []
                                    }
                    else:
                        response_data = {
                            "status": "false",
                            "message": "Не вказана клініка "
                            }
                except:
                    response_data = {
                        "status": "false",
                        "message": "Некоректний формат дати"
                        }
            elif action == "react":
                data = request_data.get("data")
                time = request_data.get("time")
                try:
                    datetime.strptime(data, "%Y-%m-%d (%A)")
                    datetime.strptime(time, "%H:%M")
                    cursor.execute("SELECT 1 FROM clinics WHERE name = ?", (request_data.get("clinic"),))
                    if cursor.fetchone():
                        Cursor.execute("SELECT 1 FROM data_store WHERE data = ? AND clinic = ? LIMIT 1", (request_data.get("data"), request_data.get("clinic")))
                        if Cursor.fetchone():
                            Cursor.execute("SELECT list_time FROM data_store WHERE data = ? AND clinic = ?", (request_data.get("data"), request_data.get("clinic")))
                            Row = Cursor.fetchone()
                            LIst = json.loads(Row[0]) if Row and Row[0] else []
                            if request_data.get("time") in LIst:
                                response_data = {
                                    "status": "end",
                                    "result": "False"
                                    }
                            else:
                                LIst.append(request_data.get("time"))
                                apdate_list = json.dumps(LIst)
                                Cursor.execute(
                                    "UPDATE data_store SET list_time = ? WHERE data = ? AND clinic = ?",
                                    (apdate_list, request_data.get("data"), request_data.get("clinic")),
                                )
                                CONN.commit()
                                cursor.execute(
                                    "INSERT INTO appointments (login, clinic, data, time) VALUES (?, ?, ?, ?)",
                                    (request_data.get("login"), request_data.get("clinic"), request_data.get("data"), request_data.get("time"))
                                )
                                conn.commit()

                                response_data = {
                                    "status": "end",
                                    "result": "True"
                                    }
                                logging.info("Запис успішний")
                                RECUEST = str(request_data.get("data")) + str(request_data.get("time"))
                                cursor.execute(
                                    "UPDATE users SET registration = ? WHERE login = ?", (RECUEST, request_data.get("login")))
                                conn.commit()
                                response_data = {
                                    "status": "end",
                                    "result": "True"
                                    }
                                logging.info("Запись успішна")
                except:
                    response_data = {
                        "status": "false",
                        "message": "Некоректний формат дати або часу"
                        }
            elif action == "tips":
                CURSOR.execute("SELECT tips FROM view_store WHERE view = ?", (request_data.get("view"),))
                result = CURSOR.fetchone()
                if result is None:
                    response_data = {
                        "status": "false",
                        "message": "такого виду немає в базі даних"
                        }
                        
                else:
                    response_data = {
                        "status": "end",
                        "tips": result
                        }
                    logging.info("Поради успішно знайдені")
            elif action == "get_all_appointments":
                if request_data.get("login", "").strip().lower() == "admin":
                    cursor.execute("SELECT login, clinic, data, time FROM appointments")
                    rows = cursor.fetchall()
                    appointments_list = [
                        {"login": r[0], "clinic": r[1], "data": r[2], "time": r[3]}
                        for r in rows
                    ]
                    response_data = {"status": "end", "result": "True", "appointments": appointments_list}
            elif action == "get_my_appointments":
                user_login = request_data.get("login")
                cursor.execute(
                    "SELECT clinic, data, time FROM appointments WHERE login = ? ORDER BY data, time",
                    (user_login,)
                )
                rows = cursor.fetchall()
                    
                my_list = [{"clinic": r[0], "data": r[1], "time": r[2]} for r in rows]
                    
                response_data = {
                    "status": "end",
                    "result": "True",
                    "appointments": my_list
                }
            elif action == "add_clinic":
                if request_data.get("login") == "admin":
                    new_clinic = request_data.get("clinic_name", "").strip()
                    if new_clinic:
                        try:
                            cursor.execute("INSERT INTO clinics (name) VALUES (?)", (new_clinic,))
                            conn.commit()
                            response_data = {"status": "end", "result": "True", "message": "Клініку додано"}
                        except sqlite3.IntegrityError:
                            response_data = {"status": "end", "result": "False", "message": "Така клініка вже існує"}
                    else:
                        response_data = {"status": "end", "result": "False", "message": "Назва не може бути порожньою"}
                else:
                    response_data = {"status": "false", "message": "Доступ заборонено"}

            elif action == "get_clinics":
                cursor.execute("SELECT name FROM clinics")
                rows = cursor.fetchall()
                clinics_list = [r[0] for r in rows]
                response_data = {
                    "status": "end",
                    "result": "True",
                    "clinics": clinics_list
                }
            
        return response_data
    except Exception as e:
        print(f"Помилка обробки запиту: {e}")
        return {"status": "error", "message": str(e)}
    finally:
        cursor.close()

logging.basicConfig(
    level=logging.INFO,
    filename="server.log",
    filemode="a+",
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
if __name__ == "__main__":
    #start_server()
    port = int(os.environ.get("PORT", 65432))
    uvicorn.run(app, host="0.0.0.0", port=port)
