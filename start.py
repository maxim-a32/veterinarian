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
import re

def main(page: ft.Page):
    SERVER_URL = "https://veterinarian-87ez.onrender.com/api"
    #SERVER_URL = "http://localhost:65432/api"
    page.bgcolor = ft.Colors.YELLOW
    host = "127.0.0.1"
    port = 65432
    e_mail = "maxsand08@gmail.com"
    #loginnn = ""
    #client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    #client_socket.connect((host, port))
    if platform.system() == "Android":
        notifications = FletAndroidNotifications()
        page.overlay.append(notifications)
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER    
    login = ft.TextField(value="Логін", label="Логін", text_align=ft.TextAlign.RIGHT, width=100, visible=False)
    password = ft.TextField(value="Пароль", label="Пароль", text_align=ft.TextAlign.RIGHT, width=100, visible=False)
    Text = ft.Text("Якщо ви в перше користуєтеся цією програмою \n то створіть новий акаунт якщо ні то увійдіть у вже існуючий", size=20, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER)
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
        btn_beginng.visible = True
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
        #appointments_view.visible = False
        view_btn.visible = False
        records_screen.visible = False
        btn_new_clinic.visible = False
        add_clinic_screen.visible = False
        btn_beginng.visible = False
    def regis(event: ft.ControlEvent):
        MESEG = {
            "login": login.value,
            "parol": password.value,
            "action": "registration"
            }
        if login.value != "admin" and not is_valid_email(login.value):
            Text.value = "Логін має бути коректною електронною поштою!"
            Text.color = ft.Colors.RED
            page.update()
            return
        else:
            result = meseg(MESEG)
            if result["status"] == "end":
                Text.value = "status"
                if result["result"] == "True":
                    #global loginnn
                    loginnn = login.value
                    Text.value = "Приємного використання"
                    logging.info("вхід успішний")
                    Start()
                    
                else:
                    Text.value = "Такий користувач вже існує"
                    Text.color = ft.Color.red
    def Log_in(event: ft.ControlEvent):
        no_visible()
        btn_Log_in.visible = True
        login.visible = True
        password.visible = True
        btn_beginng.visible = True
        btn_Log_in.on_click = LogIn
        Text.value = "Уведіть свій логін і пароль"
        page.update()
    def LogIn():
        MESEG = {
            "login": login.value,
            "parol": password.value,
            "action": "LOG_IN"
            }
        if login.value != "admin" and not is_valid_email(login.value):
            Text.value = "Логін має бути коректною електронною поштою!"
            Text.color = ft.Colors.RED
            page.update()
            return
        else:
            result = meseg(MESEG)
            
            if result["status"] == "end":
                if result["result"] == "True":
                    global loginnn
                    #loginnn = ""
                    loginnn = login.value
                    Text.value = "Приємного використання"
                    logging.info("Нового користувача успішно додано")
                    print(loginnn)
                    if loginnn == "admin":
                        view_btn.content = "Всі записи клієнтів (Адмін)"
                        btn_new_clinic.visible = True
                    else:
                        view_btn.content = "Мої записи"
                    Start()
                else:
                    Text.value = "Неправильний логін або пароль"
                    Text.color = ft.Colors.RED
    def Start():
        no_visible()
        Text.color = ft.Colors.BLACK
        btn_recording.visible = True
        btn_tips_online.visible = True
        btn_tips_ofline.visible = True
        btn_find_food.visible = True
        btn_find_veterinarian.visible = True
        view_btn.visible = True
        print(loginnn)
        if login.value == "admin":
            btn_new_clinic.visible = True
        
        page.update()
    async def Recording(event: ft.ControlEvent):
        MESEG = {
            "action": "react",
            "login": login.value,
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
        btn_start.visible = True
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
        Meseg["login"] = login.value
        Meseg["parol"] = password.value
        #json_meseg = json.dumps(Meseg)
        #client_socket.sendall(json_meseg.encode("utf-8"))
        response = requests.post(SERVER_URL, json=Meseg)
        logging.info("Запит надіслано")
        #data = client_socket.recv(2048)
        data = response.json()
        logging.info("Запит прийнято")
        return data
        #return json.loads(data.decode("utf-8"))
    def TIME(event: ft.ControlEvent):
        no_visible()
        date_dropdown.visible = True
        response = meseg({"action": "get_clinics"})
        if response and response.get("result") == "True":
            clinics = response.get("clinics", [])
            clinic_dropdown.options = [ft.dropdown.Option(name) for name in clinics]
        
        clinic_dropdown.visible = True
        btn_time.visible = True
        btn_start.visible = True
    def TIme(event: ft.ControlEvent):
        MESEG = {
            "action": "info_time",
            "login": login.value,
            "data": date_dropdown.value,
            "clinic": clinic_dropdown.value
            }
        print(login.value)
        print(clinic_dropdown.value)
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
        btn_start.visible = True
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
                "INSERT OR REPLACE INTO view_store (view, tips) VALUES (?, ?)", (str(data["tips"]), animal_dropdown.value))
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
    def load_appointments(e):
        no_visible()
        btn_start.visible = True
        records_screen.visible = True
        
        is_admin = (login.value == "admin")
        
        Meseg = {
            "action": "get_all_appointments" if is_admin else "get_my_appointments",
            "login": login.value
        }

        response = meseg(Meseg) 

        appointments_view.controls.clear()

        if response and response.get("result") == "True":
            records = response.get("appointments", [])
            
            if not records:
                appointments_view.controls.append(
                    ft.Text("Записів поки немає", size=16, italic=True, color=ft.Colors.GREY)
                )
            else:
                for item in records:
                    card = create_appointment_card(item, is_admin=is_admin)
                    appointments_view.controls.append(card)
        else:
            appointments_view.controls.append(
                ft.Text("Помилка отримання даних із сервера", color=ft.Colors.RED)
            )

        page.update()
    def create_appointment_card(item: dict, is_admin: bool = False):
        card_content = [
            ft.Row(
                [
                    ft.Icon(ft.Icons.LOCAL_HOSPITAL, color=ft.Colors.TEAL),
                    ft.Text(f"Клініка: {item['clinic']}", weight=ft.FontWeight.BOLD, size=16),
                ]
            ),
            ft.Row(
                [
                    ft.Icon(ft.Icons.CALENDAR_TODAY, size=18, color=ft.Colors.BLUE_GREY),
                    ft.Text(f"Дата: {item['data']}", size=14),
                ]
            ),
            ft.Row(
                [
                    ft.Icon(ft.Icons.ACCESS_TIME, size=18, color=ft.Colors.BLUE_GREY),
                    ft.Text(f"Час: {item['time']}", size=14),
                ]
            ),
        ]

        if is_admin:
            card_content.insert(
                0,
                ft.Row(
                    [
                        ft.Icon(ft.Icons.PERSON, color=ft.Colors.ORANGE),
                        ft.Text(f"Клієнт: {item['login']}", weight=ft.FontWeight.W_600, color=ft.Colors.ORANGE_800),
                    ]
                ),
            )

        return ft.Card(
            elevation=2,
            content=ft.Container(
                padding=15,
                content=ft.Column(card_content, spacing=8),
            ),
        )
    def save_new_clinic(e):
        clinic_name = new_clinic_input.value.strip()
        if not clinic_name:
            add_clinic_status.value = "Введіть назву клініки!"
            add_clinic_status.color = ft.Colors.RED
            page.update()
            return

        response = meseg({
            "action": "add_clinic",
            "login": login.value,
            "clinic_name": clinic_name
        })

        if response and response.get("result") == "True":
            add_clinic_status.value = f"Клініку «{clinic_name}» успішно додано!"
            add_clinic_status.color = ft.Colors.GREEN
            new_clinic_input.value = ""
        else:
            add_clinic_status.value = response.get("message", "Помилка додавання")
            add_clinic_status.color = ft.Colors.RED

        page.update()
    def open_add_clinic(e):
        no_visible()
        new_clinic_input.value = ""
        add_clinic_status.value = ""
        add_clinic_screen.visible = True
        btn_start.visible = True
        page.update()
    def is_valid_email(email: str) -> bool:
        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        return bool(re.match(pattern, email.strip()))
    def beginning(e):
        no_visible()
        Text.value = "Якщо ви в перше користуєтеся цією програмою \n то створіть новий акаунт якщо ні то увійдіть у вже існуючий"
        btn_regis.visible = True
        btn_regis.on_click = registration
        btn_Log_in.visible = True
        btn_Log_in.on_click = Log_in
    # Кнопки які на головному вікні і вікні входу
    btn_regis = ft.TextButton(content=ft.Text("Створити новий акаунт"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), on_click=registration)
    btn_Log_in = ft.TextButton(content=ft.Text("Увійти"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), on_click=Log_in)
    btn_recording = ft.TextButton(content=ft.Text("Записитися на прийом до ветеринара"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=TIME)
    btn_tips_online = ft.TextButton(content=ft.Text("Поради по догляду завантажити"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=tips_online)
    btn_tips_ofline = ft.TextButton(content=ft.Text("Поради по догляду переглянути"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=tips_ofline)
    btn_find_food = ft.TextButton(content=ft.Text("Знайти Зоомагазин"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=find_food)
    btn_find_veterinarian = ft.TextButton(content=ft.Text("Знайти ветеринара"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=find_a_veterinarian)
    btn_new_clinic = ft.TextButton(content=ft.Text("Додати нову клініку"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), on_click=open_add_clinic, visible=False)
  
    btn_beginng = ft.TextButton(content=ft.Text("назад"), style=ft.ButtonStyle(bgcolor=ft.Colors.GREEN_900, color="Yellow"), visible=False, on_click=beginning)
    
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
    
    appointments_view = ft.ListView(
        spacing=10,
        padding=10,
        height=400,
    )

    list_container = ft.Container(
        content=appointments_view,
        width=450,
    )

    records_screen = ft.Column(
        controls=[
            list_container,
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        alignment=ft.MainAxisAlignment.CENTER,
        visible=False,
    )
    new_clinic_input = ft.TextField(
        label="Назва нової клініки (напр. ВетПлюс, вул. Садова 5)",
        width=400
    )
    save_clinic_btn = ft.Button(
        content="Додати клініку",
        icon=ft.Icons.ADD_BUSINESS,
        style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"),
        on_click=save_new_clinic
    )
    add_clinic_status = ft.Text("")

    add_clinic_screen = ft.Column(
        controls=[
            ft.Text("Додавання нової клініки", size=20, weight=ft.FontWeight.BOLD),
            new_clinic_input,
            save_clinic_btn,
            add_clinic_status,
        ],
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        visible=False
    )
    # елементи для виконання методів
    btn_time = ft.TextButton(content=ft.Text("Обрати час"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=TIme)
    btn_Time = ft.TextButton(content=ft.Text("Записатися на прийом"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=Recording)
    btn_back = ft.TextButton(content=ft.Text("повернутися назад"), style=ft.ButtonStyle(bgcolor=ft.Colors.GREEN_900, color="Yellow"), visible=False, on_click=TIME)
    btn_sity = ft.TextButton(content=ft.Text("знайти"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=search_shops)
    btn_download = ft.TextButton(content=ft.Text("завантажити"), style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), visible=False, on_click=download)
    sity = ft.TextField(label="Ведіть місто", text_align=ft.TextAlign.RIGHT, width=100, visible=False)
    text_container = ft.Text(selectable=True, size=16, visible=False)
    btn_start = ft.TextButton(content=ft.Text("на головну сторінку"), style=ft.ButtonStyle(bgcolor=ft.Colors.GREEN_900, color="Yellow"), visible=False, on_click=start)
    result_text = ft.ValueLabel if hasattr(ft, 'ValueLabel') else ft.Text("Натисніть кнопку для пошуку")
    result_text.visible = False
    status_text = ft.Text(visible=False)

    
    view_btn = ft.Button(content="Мої записи", style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE, color="yellow"), on_click=load_appointments, visible=False)
    page.add(
        ft.Row(
            alignment=ft.MainAxisAlignment.CENTER,
            controls=[
                ft.Column(
                    width=300,  
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                    spacing=12,
                    alignment=ft.MainAxisAlignment.CENTER,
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
                        add_clinic_screen,
                        btn_new_clinic,
                        view_btn,
                        records_screen,
                        btn_beginng,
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
