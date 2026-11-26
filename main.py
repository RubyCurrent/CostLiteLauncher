import os
import json

from kivy.app import App
from kivy.metrics import dp, sp
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.slider import Slider
from kivy.uix.spinner import Spinner
from kivy.uix.popup import Popup
from kivy.graphics import Color, RoundedRectangle

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
SETTINGS = os.path.join(DATA, "settings.json")

BG = (0.035, 0.04, 0.075, 1)
PANEL = (0.085, 0.09, 0.16, 1)
PURPLE = (0.43, 0.20, 0.95, 1)
BLUE = (0.16, 0.40, 0.95, 1)
WHITE = (0.94, 0.94, 1, 1)
MUTED = (0.64, 0.66, 0.78, 1)
GREEN = (0.20, 0.80, 0.48, 1)


def get_ram():
    try:
        import psutil
        return psutil.virtual_memory().total // (1024 * 1024)
    except Exception:
        try:
            return (
                os.sysconf("SC_PAGE_SIZE")
                * os.sysconf("SC_PHYS_PAGES")
                // (1024 * 1024)
            )
        except Exception:
            return 4096


def load_settings():
    try:
        with open(SETTINGS, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {
            "nickname": "Player",
            "version": "1.21.4",
            "loader": "Vanilla",
            "ram_mb": 1024
        }


def save_settings(data):
    os.makedirs(DATA, exist_ok=True)
    with open(SETTINGS, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


class Card(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(
            orientation="vertical",
            padding=dp(14),
            spacing=dp(8),
            size_hint_y=None,
            **kwargs
        )
        self.bind(minimum_height=self.setter("height"))

        with self.canvas.before:
            Color(*PANEL)
            self.bg = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(16)]
            )

        self.bind(pos=self.update_bg, size=self.update_bg)

    def update_bg(self, *args):
        self.bg.pos = self.pos
        self.bg.size = self.size


class CostLite(App):
    def build(self):
        self.title = "CostLite Launcher"
        self.settings = load_settings()

        self.ram_total = get_ram()
        self.ram_max = int(self.ram_total * 0.30)

        self.ram_value = min(
            self.settings.get("ram_mb", 1024),
            self.ram_max
        )

        Window.clearcolor = BG

        root = BoxLayout(orientation="vertical")

        header = BoxLayout(
            size_hint_y=None,
            height=dp(65),
            padding=dp(14)
        )

        header.add_widget(Label(
            text="[b]COSTLITE[/b] [color=9B65FF]LAUNCHER[/color]",
            markup=True,
            font_size=sp(21),
            halign="left"
        ))

        self.page_title = Label(
            text="v1.0",
            size_hint_x=None,
            width=dp(55),
            color=MUTED
        )
        header.add_widget(self.page_title)

        root.add_widget(header)

        self.content = BoxLayout()
        root.add_widget(self.content)

        nav = GridLayout(
            cols=5,
            size_hint_y=None,
            height=dp(65),
            spacing=dp(3),
            padding=dp(4)
        )

        pages = [
            ("⌂", "Главная"),
            ("▦", "Версии"),
            ("✦", "Моды"),
            ("▣", "Контент"),
            ("⚙", "Настройки")
        ]

        for icon, name in pages:
            nav.add_widget(
                self.make_button(
                    icon + "\n" + name,
                    lambda btn, p=name: self.show_page(p),
                    PURPLE if name == "Главная" else PANEL
                )
            )

        root.add_widget(nav)

        self.show_page("Главная")
        return root

    def make_button(self, text, callback, color=PANEL):
        button = Button(
            text=text,
            font_size=sp(14),
            background_normal="",
            background_color=color,
            color=WHITE,
            size_hint_y=None,
            height=dp(52)
        )
        button.bind(on_press=callback)
        return button

    def make_label(self, text, size=15, color=WHITE):
        return Label(
            text=text,
            font_size=sp(size),
            color=color,
            size_hint_y=None,
            height=dp(34),
            halign="left",
            valign="middle"
        )

    def add_card(self, parent, title, description):
        card = Card()
        card.add_widget(self.make_label(title, 18))
        card.add_widget(self.make_label(description, 13, MUTED))
        parent.add_widget(card)
        return card

    def show_page(self, page):
        self.content.clear_widgets()
        self.page_title.text = page

        scroll = ScrollView(
            do_scroll_x=False,
            bar_width=dp(3)
        )

        body = BoxLayout(
            orientation="vertical",
            padding=dp(14),
            spacing=dp(12),
            size_hint_y=None
        )
        body.bind(minimum_height=body.setter("height"))

        scroll.add_widget(body)
        self.content.add_widget(scroll)

        if page == "Главная":
            self.home(body)
        elif page == "Версии":
            self.versions(body)
        elif page == "Моды":
            self.mods(body)
        elif page == "Контент":
            self.content_page(body)
        elif page == "Настройки":
            self.settings_page(body)

    def home(self, body):
        body.add_widget(self.make_label(
            "ТВОЙ MINECRAFT НАЧИНАЕТСЯ ЗДЕСЬ",
            16,
            MUTED
        ))

        profile = Card()
        profile.add_widget(self.make_label(
            "ПРОФИЛЬ COSTLITE ID", 13, MUTED
        ))
        profile.add_widget(self.make_label(
            self.settings["nickname"], 23
        ))
        profile.add_widget(self.make_button(
            "Управление аккаунтами",
            lambda x: self.show_accounts(),
            PURPLE
        ))
        body.add_widget(profile)

        game = Card()
        game.add_widget(self.make_label(
            "MINECRAFT JAVA EDITION", 21
        ))
        game.add_widget(self.make_label(
            "Выбранная версия", 13, MUTED
        ))

        game.add_widget(self.make_label(
            self.settings["version"] + "  " +
            self.settings["loader"],
            19
        ))

        game.add_widget(self.make_button(
            "ВЫБРАТЬ ВЕРСИЮ",
            lambda x: self.show_page("Версии"),
            BLUE
        ))

        game.add_widget(self.make_button(
            "▶  ИГРАТЬ",
            self.launch_game,
            PURPLE
        ))
        body.add_widget(game)

        self.add_card(
            body,
            "Загрузчики",
            "Vanilla • Forge • Fabric • NeoForge • Quilt • OptiFine"
        )

        self.add_card(
            body,
            "Моды",
            "Управление установленными модификациями"
        )

        self.add_card(
            body,
            "Ресурс-паки и шейдеры",
            "Импорт, управление и просмотр"
        )

        self.add_card(
            body,
            "Сборки",
            "Создание и импорт игровых сборок"
        )

        ram_card = Card()
        ram_card.add_widget(self.make_label(
            "ОПЕРАТИВНАЯ ПАМЯТЬ", 17
        ))
        ram_card.add_widget(self.make_label(
            f"{self.ram_value} МБ / {self.ram_max} МБ",
            16,
            GREEN
        ))
        ram_card.add_widget(self.make_button(
            "Настройки ОЗУ",
            lambda x: self.show_page("Настройки"),
            BLUE
        ))
        body.add_widget(ram_card)

    def versions(self, body):
        body.add_widget(self.make_label(
            "УСТАНОВЛЕННЫЕ И ДОСТУПНЫЕ ВЕРСИИ", 17
        ))

        self.version_spinner = Spinner(
            text=self.settings["version"],
            values=(
                "1.21.11", "1.21.10", "1.21.9",
                "1.21.8", "1.21.7", "1.21.6",
                "1.21.5", "1.21.4", "1.21.1",
                "1.20.4", "1.20.1", "1.19.4",
                "1.18.2", "1.16.5", "1.12.2",
                "1.8.9", "1.7.10"
            ),
            size_hint_y=None,
            height=dp(52),
            background_normal="",
            background_color=PANEL
        )
        body.add_widget(self.version_spinner)

        self.loader_spinner = Spinner(
            text=self.settings["loader"],
            values=(
                "Vanilla", "Forge", "Fabric",
                "NeoForge", "OptiFine", "Quilt",
                "LiteLoader"
            ),
            size_hint_y=None,
            height=dp(52),
            background_normal="",
            background_color=PANEL
        )
        body.add_widget(self.loader_spinner)

        body.add_widget(self.make_button(
            "СОХРАНИТЬ ВЫБОР",
            self.save_version,
            PURPLE
        ))

        self.add_card(
            body,
            "Установка версий",
            "Каталог будет подключён к официальному "
            "манифесту Minecraft и источникам загрузчиков."
        )

    def save_version(self, instance):
        self.settings["version"] = self.version_spinner.text
        self.settings["loader"] = self.loader_spinner.text
        save_settings(self.settings)
        self.show_message("Выбор сохранён")

    def mods(self, body):
        body.add_widget(self.make_label("УПРАВЛЕНИЕ МОДАМИ", 18))

        self.add_card(
            body,
            "Установленные моды",
            "Просмотр, включение и отключение модов."
        )

        body.add_widget(self.make_button(
            "ОТКРЫТЬ ПАПКУ MODS",
            lambda x: self.show_message(
                "Файловый менеджер подключим следующим этапом."
            ),
            PURPLE
        ))

        body.add_widget(self.make_button(
            "НАЙТИ МОДЫ",
            lambda x: self.show_message(
                "Каталог Modrinth подключим следующим этапом."
            ),
            BLUE
        ))

    def content_page(self, body):
        body.add_widget(self.make_label(
            "КАТАЛОГ КОНТЕНТА", 18
        ))

        for title, description in [
            ("Ресурс-паки", "Текстуры и оформление Minecraft"),
            ("Шейдеры", "Графические эффекты"),
            ("Сборки", "Готовые игровые комплекты"),
            ("Поиск", "Поиск модов и другого контента"),
            ("Загрузки", "Очередь и история загрузок"),
            ("Резервные копии", "Сохранение игровых данных")
        ]:
            self.add_card(body, title, description)

    def settings_page(self, body):
        body.add_widget(self.make_label(
            "НАСТРОЙКИ ЛАУНЧЕРА", 18
        ))

        self.add_card(
            body,
            "Устройство",
            f"Общая физическая ОЗУ: "
            f"{self.ram_total // 1024} ГБ"
        )

        ram_card = Card()
        ram_card.add_widget(self.make_label(
            "ВЫДЕЛЕНИЕ ОЗУ", 18
        ))

        self.ram_label = self.make_label(
            f"{self.ram_value} МБ", 20, GREEN
        )
        ram_card.add_widget(self.ram_label)

        ram_card.add_widget(self.make_label(
            f"Максимум: {self.ram_max} МБ (30%)",
            12, MUTED
        ))

        slider = Slider(
            min=max(256, min(512, self.ram_max)),
            max=max(256, self.ram_max),
            value=max(
                max(256, min(512, self.ram_max)),
                min(self.ram_value, max(256, self.ram_max))
            ),
            step=128
        )

        slider.bind(value=self.change_ram)
        ram_card.add_widget(slider)

        ram_card.add_widget(self.make_button(
            "СОХРАНИТЬ ОЗУ",
            self.save_ram,
            PURPLE
        ))

        body.add_widget(ram_card)

        for title, description in [
            ("Java Runtime", "Управление версиями Java"),
            ("Аккаунты", "CostLite ID и Microsoft"),
            ("Синхронизация", "Настройки и профили"),
            ("Резервные копии", "Восстановление данных"),
            ("Обновления", "Версия лаунчера и обновления"),
            ("Диагностика", "Логи и проверка системы")
        ]:
            self.add_card(body, title, description)

    def change_ram(self, slider, value):
        self.ram_value = int(value // 128 * 128)
        self.ram_label.text = f"{self.ram_value} МБ"

    def save_ram(self, instance):
        self.settings["ram_mb"] = min(
            self.ram_value,
            self.ram_max
        )
        save_settings(self.settings)
        self.show_message("Настройки ОЗУ сохранены")

    def show_accounts(self):
        box = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            padding=dp(12)
        )

        name = TextInput(
            text=self.settings["nickname"],
            multiline=False,
            hint_text="Никнейм",
            size_hint_y=None,
            height=dp(48)
        )

        box.add_widget(self.make_label("ЛОКАЛЬНЫЙ ПРОФИЛЬ", 17))
        box.add_widget(name)

        box.add_widget(self.make_button(
            "СОХРАНИТЬ ПРОФИЛЬ",
            lambda x: self.save_name(name.text),
            PURPLE
        ))

        box.add_widget(self.make_label(
            "Microsoft OAuth подключим отдельным этапом.",
            12, MUTED
        ))

        popup = Popup(
            title="Аккаунты",
            content=box,
            size_hint=(0.9, 0.55)
        )
        popup.open()
        self.account_popup = popup

    def save_name(self, name):
        if name.strip():
            self.settings["nickname"] = name.strip()
            save_settings(self.settings)
            self.account_popup.dismiss()
            self.show_page("Главная")

    def launch_game(self, instance):
        self.show_message(
            "Игровой движок ещё не подключён. "
            "Сейчас создаём интерфейс и системы."
        )

    def show_notifications(self, instance):
        self.show_message("Уведомлений пока нет.")

    def show_message(self, message):
        popup = Popup(
            title="CostLite Launcher",
            content=Label(text=message),
            size_hint=(0.85, 0.3)
        )
        popup.open()


if __name__ == "__main__":
    os.makedirs(DATA, exist_ok=True)
    CostLite().run()
