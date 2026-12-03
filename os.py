import shutil
import time
import keyboard
import json
import sys

width = 0
height = 0
running = True
back_light = 46
con = "login1"
username = ""
password = ""
cursor_pos = 0  # Позиция курсора внутри активного поля
try:
    with open(".users", "r", encoding="utf-8") as file:
        users = json.load(file)
except FileNotFoundError:
    with open(".users", "w", encoding="utf-8") as file:
        con = "newuser"

def get_size():
    global width, height
    size = shutil.get_terminal_size()
    width = size.columns
    height = size.lines


def key():
    global username, password, con, cursor_pos, running
    event = keyboard.read_event(suppress=True)
    if "login" in con:
        if event.event_type == keyboard.KEY_DOWN:
            k = event.name

            # Переключение между полями (Стрелки вверх/вниз или Tab)
            if k in ('up', 'down', 'tab'):
                if con == "login1":
                    con = "login2"
                    cursor_pos = len(password)
                elif con == "login2":
                    con = "login1"
                    cursor_pos = len(username)

            # Перемещение курсора влево
            elif k == 'left':
                cursor_pos = max(0, cursor_pos - 1)

            # Перемещение курсора вправо
            elif k == 'right':
                max_len = len(username) if con == "login1" else len(password)
                cursor_pos = min(max_len, cursor_pos + 1)

            # В начало / конец строки
            elif k == 'home':
                cursor_pos = 0
            elif k == 'end':
                cursor_pos = len(username) if con == "login1" else len(password)

            # Подтверждение (Enter)
            elif k == 'enter':
                if con == "login1":
                    con = "login2"
                    cursor_pos = len(password)
                elif con == "login2":
                    if username in users and password == users[username][0]:
                        global back_light
                        con = "main"
                        back_light = 40
                    else:
                        global width, height
                        screen = []
                        password = ""
                        username = ""
                        con = "login1"
                        for _ in range(height):
                            screen.append(f"\033[{back_light}m \033[0m" * width)
                        pad = width // 2 - 14
                        screen[height // 2 - 7] = (
                            f"\033[{back_light};30m" + " " * pad + "WRONG USERNAME OR PASSWORD !" +
                            " " * max(0, width - pad - 28) + "\033[0m"
                        )
                        print("\033[H" + "\n".join(screen), end="")
                        try: time.sleep(3)
                        except KeyboardInterrupt: running = False

            # Удаление символа слева от курсора (Backspace)
            elif k == 'backspace':
                if cursor_pos > 0:
                    if con == "login1":
                        username = username[:cursor_pos - 1] + username[cursor_pos:]
                    else:
                        password = password[:cursor_pos - 1] + password[cursor_pos:]
                    cursor_pos -= 1

            # Удаление символа под курсором (Delete)
            elif k == 'delete':
                if con == "login1" and cursor_pos < len(username):
                    username = username[:cursor_pos] + username[cursor_pos + 1:]
                elif con == "login2" and cursor_pos < len(password):
                    password = password[:cursor_pos] + password[cursor_pos + 1:]

            # Вставка пробела или символа в позицию курсора
            elif k == 'space' or len(k) == 1:
                char = ' ' if k == 'space' else k
                if con == "login1":
                    username = username[:cursor_pos] + char + username[cursor_pos:]
                else:
                    password = password[:cursor_pos] + char + password[cursor_pos:]
                cursor_pos += 1
        if con == "login3":
            if users[username] and password == users[username][1]:
                con = "main"
            else:
                screen = []
                for _ in range(height):
                    screen.append(f"\033[{back_light}m \033[0m" * width)
                screen[height // 2 - 7] = (
                            f"\033[{back_light};30m" + " " * 14 + "WRONG USERNAME OR PASSWORD !" +
                            " " * max(0, width - 14 - 28) + "\033[0m"
                        )
                print("\033[H" + "\n".join(screen), end="")
                try: time.sleep(1)
                except KeyboardInterrupt: running = False

def format_field_with_cursor(text, is_active, pos):
    if not is_active:
        return text
    # Если курсор в конце строки — рисуем '_'
    if pos >= len(text):
        return text + "\033[7m \033[27m"
    # Если курсор на букве — подсвечиваем её инверсией цветов (\033[7m)
    return (
        text[:pos] +
        f"\033[7m{text[pos]}\033[27m" +
        text[pos + 1:]
    )


def render():
    global width, height, back_light, con, password, username, cursor_pos
    get_size()
    screen = []
    for _ in range(height):
        screen.append(f"\033[{back_light}m \033[0m" * width)

    if "login" in con:
        pad_title = width // 2 - 5
        pad_user = width // 2 - 10
        pad_pass = width // 2 - 10

        # Формируем текст с учётом позиции курсора
        user_display = format_field_with_cursor(username, con == "login1", cursor_pos)
        pass_masked = '■' * len(password)
        pass_display = format_field_with_cursor(pass_masked, con == "login2", cursor_pos)

        # Считаем реальную видимую длину (без ANSI-кодов подсветки)
        user_visible_len = 10 + len(username) + (1 if con == "login1" and cursor_pos >= len(username) else 0)
        pass_visible_len = 10 + len(password) + (1 if con == "login2" and cursor_pos >= len(password) else 0)

        screen[height // 2 - 7] = (
            f"\033[{back_light};30m" + " " * pad_title + "LOGIN" +
            " " * max(0, width - pad_title - 5) + "\033[0m"
        )
        screen[height // 2 - 5] = (
            f"\033[{back_light};30m" + " " * pad_user + f"Username: {user_display}" +
            " " * max(0, width - pad_user - user_visible_len) + "\033[0m"
        )
        screen[height // 2 - 3] = (
            f"\033[{back_light};30m" + " " * pad_pass + f"Password: {pass_display}" +
            " " * max(0, width - pad_pass - pass_visible_len) + "\033[0m"
        )
    if con == "main":
        screen[height - 1] = "\033[47;30m(π)  " + "T" + " " * (width - 11) + f"{time.strftime("%H:%M", time.localtime())}\033[0m"
        if

    print("\033[H" + "\n".join(screen), end="", flush=True)


get_size()
while running:
    try:
        render()
        key()
        time.sleep(0.03)
    except KeyboardInterrupt:
        running = False
        print("\033[H\033[2J/kill symbol_OS")
