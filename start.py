import flet as ft
import socket
import json
import sqlite3
from datetime import datetime, timedelta
import requests
from urllib.parse import quote
from flet_android_notifications import FletAndroidNotifications
import platform
import webbrowser
import logging

def main(page: ft.Page):
    page.bgcolor = ft.Colors.YELLOW
    host = "127.0.0.1"
    port = 65432
    e_mail = "maxsand08@gmail.com"
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect((host, port))
    if platform.system() == "Android":
        notifications = FletAndroidNotifications()
        page.overlay.append(notifications)
    page.vertical_alignment = ft.MainAxisAlignment.CENTER    
    login = ft.TextField(value="Логін", label="Логін", text_align=ft.TextAlign.RIGHT, width=100, visible=False)
    password = ft.TextField(value="Пароль", label="Пароль", text_align=ft.TextAlign.RIGHT, width=100, visible=False)
    Text = ft.Text("Якщо ви в перше користуєтеся цією програмою \n то створіть новий акаунт якщо ні то увійдіть у вже існуючий", size=20, weight=ft.FontWeight.BOLD)
    loginnn = ""
    conn = sqlite3.connect("animal_database.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS view_store (
            view TEXT PRIMARY KEY,
            tips TEXT
        )
    ''')
    conn.commit()
    def registration(event: ft.ControlEvent):
        no_visible()
        btn_regis.visible = True
        login.visible = True
        password.visible = True
        btn_regis.on_click = regis
        Text.value = "Придумайте логін і пароль та ведіть їх у відповідні поля"
        page.update()
    def no_visible():
        btn_regis.visible = False
        login.visible = False
        password.visible = False
        btn_Log_in.visible = False
        btn_recording.visible = False
        btn_tips_ofline.visible = False
        btn_tips_online.visible = False
        btn_find_food.visible = False
        btn_find_veterinarian.visible = False
        date_dropdown.visible = False
        time_dropdown.visible = False
        clinic_dropdown.visible = False
        btn_time.visible = False
        btn_Time.visible = False
        btn_back.visible = False
        animal_dropdown.visible = False
        btn_download.visible = False
        text_container.visible = False
        btn_start.visible = False
        sity.visible = False
        btn_sity.visible = False
    def regis(event: ft.ControlEvent):
        MESEG = {
            "login": login.value,
            "parol": password.value,
            "action": "registration"
            }
        result = meseg(MESEG)
        if result["status"] == "end":
            Text.value = "status"
            if result["result"] == "True":
                global loginnn
                loginnn = login.value
                Text.value = "Приємного використання"
                logging.info("вхід успішний")
                Start()
                
            else:
                Text.value = "Такий користувач вже існує"
    def Log_in(event: ft.ControlEvent):
        no_visible()
        btn_Log_in.visible = True
        login.visible = True
        password.visible = True
        btn_Log_in.on_click = LogIn
        Text.value = "Уведіть свій логін і пароль"
        page.update()
    def LogIn():
        MESEG = {
            "login": login.value,
            "parol": password.value,
            "action": "LOG_IN"
            }
        result = meseg(MESEG)
        if result["status"] == "end":
            if result["result"] == "True":
                global loginnn
                loginnn = login.value
                Text.value = "Приємного використання"
                logging.info("Нового користувача успішно додано")
                Start()
            else:
                Text.value = "Неправильний логін або пароль"
    def Start():
        no_visible()
        btn_recording.visible = True
        btn_tips_online.visible = True
        btn_tips_ofline.visible = True
        btn_find_food.visible = True
        btn_find_veterinarian.visible = True
        
        page.update()
    async def Recording(event: ft.ControlEvent):
        MESEG = {
            "action": "react",
            "login": loginnn,
            "data": date_dropdown.value,
            "time": time_dropdown.value,
            "clinic": clinic_dropdown.value
            }
        data = meseg(MESEG)
        try:
            if data["status"] == "end":
                if data["result"] == "True":
                    Text.value = "Виконання дії запису до ветеринара успішне"
                    logging.info("запись успішна")
                    if platform.system() == "Android":
                        date_part = date_dropdown.value[:5]
                        current_year = datetime.today().year
                        time_part = time_dropdown.value
                        time_part = time_part.replace(":", "-")
                        full_date_str = f"{current_year}-{date_part}-{time_part}"
                        parsed_date = datetime.strptime(full_date_str, "%Y-%m-%d-%H-%M")
                        year_short = int(parsed_date.year)
                        month = int(parsed_date.month)
                        day = int(parsed_date.day)
                        hour = int(parsed_date.hour)
                        minute = int(parsed_date.minute)
                        hour -= 1
                        target_date = datetime(year_short, month, day, hour, minute, 0)
                    
                        if target_date > datetime.now():
                            success = await notifications.schedule_notification(
                                notification_id=101,
                                title="через годину вам до ветеринара",
                                body="Через годину вам до ветеринара",
                                scheduled_time=target_date
                            )
                            if success:
                                Text.value = f"Успішно заплановано на {target_date.strftime('%d.%m.%Y %H:%M')}"
                            else:
                                Text.value = "Помилка при плануванні сповіщення."
                        else:
                            Text.value = "Вказана дата вже минула!"
                            
                        page.update()
            elif data["status"] == "false":
                print("i")
                Text.value = data["message"]
                page.update()
                Start()
        except:
            Text.value = "було отримано помилку будьласка спробуйте щераз"
            Start()
        Start()
    def tips_online(event: ft.ControlEvent):
        no_visible()
        Text.value = "поради завантажити"
        animal_dropdown.visible = True
        btn_download.visible = True
        page.update()
    def tips_ofline(event: ft.ControlEvent):
        no_visible()
        Text.value = "поради"
        text_container.visible = True
        cursor.execute("SELECT view, tips FROM view_store")
        btn_start.visible = True
        text = cursor.fetchall()
        TEXT = ""
        for i in text:
            TEXT += i[1]
            TEXT += ":\n"
            TEXT += i[0]
            TEXT += "\n"
        TEXT = TEXT.replace("\\n", "\n").replace("\\t", "\t").replace('"', '').replace("[", "").replace("]", "")
        text_container.value = TEXT
        logging.info("поради виведено")
        page.update()
    def find_food(event: ft.ControlEvent):
        Text.value = "Корм"
        no_visible()
        global search_query
        search_query = "зоомагазин"
        on_location()
    def find_a_veterinarian(event: ft.ControlEvent):
        Text.value = "Ветеринар"
        global search_query
        search_query = "Ветеринарна клініка"
        on_location()
    def meseg(Meseg):
        json_meseg = json.dumps(Meseg)
        client_socket.sendall(json_meseg.encode("utf-8"))
        logging.info("Запит надіслано")
        data = client_socket.recv(2048)
        logging.info("Запит прийнято")
        return json.loads(data.decode("utf-8"))
    def TIME(event: ft.ControlEvent):
        no_visible()
        date_dropdown.visible = True
        clinic_dropdown.visible = True
        btn_time.visible = True
    def TIme(event: ft.ControlEvent):
        MESEG = {
            "action": "info_time",
            "login": loginnn,
            "data": date_dropdown.value,
            "clinic": clinic_dropdown.value
            }
        data = meseg(MESEG)
        try:
            if data["status"] == "end":
                if data["result"] == "True":
                    time_dropdown.options = [
                        opt for opt in time_dropdown.options if opt.key not in data["time"]
                        ]
                    logging.info("перехід до обирання часу")
                    Time()
            elif data["status"] == "false":
                Text.value = data["message"]
                page.update()
        except:
            Text.value = "було отримано помилку будьласка спробуйте щераз"
            Start()
    def Time():
        no_visible()
        
        time_dropdown.visible = True
        btn_Time.visible = True
        btn_back.visible = True
        Text.value = "оберіть час"
        page.update()
    def download(event: ft.ControlEvent):
        Meseg = {
                "action": "tips",
                "view": animal_dropdown.value
                }
        data = meseg(Meseg)
        if data["status"] == "end":
            cursor.execute(
                "INSERT INTO view_store (view, tips) VALUES (?, ?)", (str(data["tips"]), animal_dropdown.value))
            conn.commit()
            logging.info("поради завантажено успішно")
        else:
            Text.value = data["message"]
        Start()
    def start(event: ft.ControlEvent):
        Start()
    def on_location():
        no_visible()
        btn_start.visible = True
        
        sity.visible = True
        btn_sity.visible = True
        page.update()

    def search_shops():
        status_text.value = "Шукаємо зоомагазини поруч..."
        global search_query
        search_query += " "
        search_query += sity.value
        try:
            url = f"https://openstreetmap.org/search?query={search_query}"
            webbrowser.open(url)
        except Exception as e:
            result_text.value = f"Помилка зв'язку з сервером: {e}"
        
        status_text.value = ""
        page.update()
    # Кнопки які на головному вікні і вікні входу
    btn_regis = ft.TextButton(content=ft.Text("Створити новий акаунт"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), on_click=registration)
    btn_Log_in = ft.TextButton(content=ft.Text("Увійти"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), on_click=Log_in)
    btn_recording = ft.TextButton(content=ft.Text("Записитися на прийом до ветеринара"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=TIME)
    btn_tips_online = ft.TextButton(content=ft.Text("Поради по догляду завантажити"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=tips_online)
    btn_tips_ofline = ft.TextButton(content=ft.Text("Поради по догляду переглянути"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=tips_ofline)
    btn_find_food = ft.TextButton(content=ft.Text("Знайти Зоомагазин"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=find_food)
    btn_find_veterinarian = ft.TextButton(content=ft.Text("Знайти ветеринара"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=find_a_veterinarian)

    date_options = []
    today = datetime.today()
    for i in range(31):
        current_date = today + timedelta(days=i)
        date_str = str(current_date.strftime("%Y-%m-%d (%A)"))
        date_options.append(ft.dropdown.Option(date_str))
        
    date_dropdown = ft.Dropdown(
        label="Оберіть дату прийому",
        options=date_options,
        width=300,
        visible=False,
        )
    time_dropdown = ft.Dropdown(
        label="оберіть час",
        width=200,
        visible=False,
        options=[
            ft.dropdown.Option(f"{hour:02d}:00")
            for hour in range(9, 19)])
    animal_dropdown = ft.Dropdown(
        label="оберіть вид",
        width=200,
        visible=False,
        options=[
            ft.dropdown.Option("кіт"),
            ft.dropdown.Option("Собака"),
            ft.dropdown.Option("риба")])
    clinic_dropdown = ft.Dropdown(
        label="оберіть клініку",
        width=200,
        visible=False,
        options=[
            ft.dropdown.Option("clinic A"),
            ft.dropdown.Option("clinic B"),
            ft.dropdown.Option("clinic C"),
            ft.dropdown.Option("clinic D")])
    # елементи для виконання методів
    btn_time = ft.TextButton(content=ft.Text("Обрати час"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=TIme)
    btn_Time = ft.TextButton(content=ft.Text("Записатися на прийом"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=Recording)
    btn_back = ft.TextButton(content=ft.Text("повернутися назад"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=TIME)
    btn_sity = ft.TextButton(content=ft.Text("знайти"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=search_shops)
    btn_download = ft.TextButton(content=ft.Text("завантажити"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=download)
    sity = ft.TextField(label="Ведіть місто", text_align=ft.TextAlign.RIGHT, width=100, visible=False)
    text_container = ft.Text(selectable=True, size=16, visible=False)
    btn_start = ft.TextButton(content=ft.Text("на головну сторінку"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=start)
    result_text = ft.ValueLabel if hasattr(ft, 'ValueLabel') else ft.Text("Натисніть кнопку для пошуку")
    result_text.visible = False
    status_text = ft.Text(visible=False)
    page.add(
        ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                ft.Column(
                    alignment=ft.MainAxisAlignment.CENTER,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Container(
                            content=Text,
                            bgcolor=ft.Colors.AMBER_100,
                            padding=12,
                            border_radius=8,
                        ),
                        login,
                        password,
                        btn_regis,
                        btn_Log_in,
                        btn_recording,
                        btn_tips_online,
                        btn_tips_ofline,
                        btn_find_food,
                        btn_find_veterinarian,
                        date_dropdown,
                        time_dropdown,
                        clinic_dropdown,
                        btn_time,
                        btn_Time,
                        btn_back,
                        animal_dropdown,
                        btn_download,
                        ft.Container(
                            content=text_container,
                            bgcolor="#93C572",
                            border_radius=8,
                        ),
                        btn_start,
                        result_text,
                        status_text,
                        sity,
                        btn_sity,
                        ],
                    )
                ]
            )
        )

logging.basicConfig(
    level=logging.INFO,
    filename="client.log",
    filemode="a+",
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
if __name__ == "__main__":
    ft.run(main)
