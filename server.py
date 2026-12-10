import socket
import threading
import json
import sqlite3
from datetime import datetime
import bcrypt
import logging
HOST = "127.0.0.1"
PORT = 65432

connn = sqlite3.connect("clinic_database.db")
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
def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    
    print(f"Сервер слухає на {HOST}:{PORT}")
    try:
        while True:
            client_socket, client_address = server.accept()

            client_thread = threading.Thread(
                target=handle_client,
                args=(client_socket, client_address, )
            )
            client_thread.start()
            print(f"Активні потоки {threading.active_count() - 1}")
    except KeyboardInterrupt:
        print("Серве зупинений")
    finally:
        conn.close()
        server.close()
def handle_client(client_socket, client_address):
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            login TEXT,
            paroly TEXT,
            registration TEXT
            )
        """
    )
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT NOT NULL,
            clinic TEXT NOT NULL,
            data TEXT NOT NULL,
            time TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clinics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL
        )
    """)
    conn.commit()
    CONN = sqlite3.connect("date_and_time.db")
    Cursor = CONN.cursor()
    Cursor.execute('''
        CREATE TABLE IF NOT EXISTS data_store (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            clinic TEXT NOT NULL,
            data TEXT NOT NULL,
            list_time TEXT NOT NULL
        )
    ''')
    CONN.commit()
    Conn = sqlite3.connect("animals.db")
    CURSOR = Conn.cursor()
    CURSOR.execute('''
        CREATE TABLE IF NOT EXISTS view_store (
            view TEXT PRIMARY KEY,
            tips TEXT
        )
    ''')
    Conn.commit()
    
    login = ""
    print(f"Клієнт {client_address} підключився")
    try:
        while True:
            raw_data = client_socket.recv(1024)
            if not raw_data:
                break
            try:
                request_data = json.loads(raw_data.decode("utf-8"))
                print(f"{client_address} отримано запит")
                response_data = {"status": "is being executed"}

                if login == "":
                    login = request_data["login"]
                    parol = request_data["parol"]
                action = request_data["action"]
                if action == "registration":
                    cursor.execute("SELECT EXISTS(SELECT 1 FROM users WHERE login = ?)", (login,))
                    if cursor.fetchone()[0] == 1:
                        response_data = {
                            "status": "end",
                            "result": "False",
                            "message": "Такий користувач вже існує"
                            }
                        login = ""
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
                    cursor.execute("SELECT paroly FROM users WHERE login = ?", (login,))
                    cursorFetchone = cursor.fetchone()
                    if cursorFetchone:
                        if bcrypt.checkpw(request_data["parol"].encode("utf-8"), cursorFetchone[0]):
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
                        login = ""
                elif action == "info_time":
                    data = request_data["data"]
                    try:
                        datetime.strptime(data, "%Y-%m-%d (%A)")
                        print(request_data["clinic"])

                        cursor.execute("SELECT 1 FROM clinics WHERE name = ?", (request_data["clinic"],))
                        clinic_exists = cursor.fetchone()
                        if clinic_exists:
                            try:
                                Cursor.execute("SELECT list_time FROM data_store WHERE clinic = ? AND data = ?", (request_data["clinic"], request_data["data"]),)
                                Row = Cursor.fetchone()
                                LIst = json.loads(Row[0]) if Row and Row[0] else []

                                Cursor.execute("SELECT 1 FROM data_store WHERE data = ? AND clinic = ? LIMIT 1", (request_data["data"], request_data["clinic"]))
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
                                        (request_data["clinic"], request_data["data"], List),
                                        )
                                    
                                    
                                    CONN.commit()
                                    response_data = {
                                        "status": "end",
                                        "result": "True",
                                        "time": []
                                        }

                            except sqlite3.OperationalError as e:
                                print(e)
                                if request_data["clinic"] in clinic:
                                    List = json.dumps([])
                                    Cursor.execute(
                                        "INSERT INTO data_store (clinic, data, list_time) VALUES (?, ?, ?)",
                                        (request_data["clinic"], request_data["data"], List),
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
                    data = request_data["data"]
                    time = request_data["time"]
                    try:
                        datetime.strptime(data, "%Y-%m-%d (%A)")
                        datetime.strptime(time, "%H:%M")
                        cursor.execute("SELECT 1 FROM clinics WHERE name = ?", (request_data["clinic"],))
                        if cursor.fetchone():
                            Cursor.execute("SELECT 1 FROM data_store WHERE data = ? AND clinic = ? LIMIT 1", (request_data["data"], request_data["clinic"]))
                            if Cursor.fetchone():
                                Cursor.execute("SELECT list_time FROM data_store WHERE data = ? AND clinic = ?", (request_data["data"], request_data["clinic"]))
                                Row = Cursor.fetchone()
                                LIst = json.loads(Row[0]) if Row and Row[0] else []
                                if request_data["time"] in LIst:
                                    response_data = {
                                        "status": "end",
                                        "result": "False"
                                        }
                                else:
                                    LIst.append(request_data["time"])
                                    apdate_list = json.dumps(LIst)
                                    Cursor.execute(
                                        "UPDATE data_store SET list_time = ? WHERE data = ? AND clinic = ?",
                                        (apdate_list, request_data["data"], request_data["clinic"]),
                                    )
                                    CONN.commit()
                                    cursor.execute(
                                        "INSERT INTO appointments (login, clinic, data, time) VALUES (?, ?, ?, ?)",
                                        (request_data["login"], request_data["clinic"], request_data["data"], request_data["time"])
                                    )
                                    conn.commit()

                                    response_data = {
                                        "status": "end",
                                        "result": "True"
                                    }
                                    logging.info("Запис успішний")
                                    RECUEST = str(request_data["data"]) + str(request_data["time"])
                                    cursor.execute(
                                        "UPDATE users SET registration = ? WHERE login = ?", (RECUEST, request_data["login"]))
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
                    CURSOR.execute("SELECT tips FROM view_store WHERE view = ?", (request_data["view"],))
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
            except json.JSONDecodeError:
                response_data = {
                    "status": "eror",
                    "message": "Некоректний формат JSON"
                    }
            response_bytes = json.dumps(response_data, ensure_ascii=False).encode("utf-8")
            client_socket.sendall(response_bytes)
            
    except ConnectionResetError:
        print(f"Клієнт {client_address} закінчив роботу програми")
    finally:
        client_socket.close()
        conn.close()
        CONN.close()
        Conn.close()
        print(f"З'єднання з {client_address} закрито.")
logging.basicConfig(
    level=logging.INFO,
    filename="server.log",
    filemode="a+",
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
if __name__ == "__main__":
    start_server()
