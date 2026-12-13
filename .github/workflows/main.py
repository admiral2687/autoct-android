import json
import os
from pathlib import Path
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.camera import Camera
from kivy.uix.scrollview import ScrollView


class BlankScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=12, spacing=8)
        layout.add_widget(Label(text="Генерация бланка (формат ПК)", size_hint_y=None, height=36))

        self.var_input = TextInput(text="1", hint_text="Номер варианта", multiline=False, size_hint_y=None, height=44)
        self.a_input = TextInput(text="15", hint_text="Вопросов Части А", multiline=False, size_hint_y=None, height=44)
        self.b_input = TextInput(text="5", hint_text="Вопросов Части Б", multiline=False, size_hint_y=None, height=44)

        layout.add_widget(self.var_input)
        layout.add_widget(self.a_input)
        layout.add_widget(self.b_input)

        btn_gen = Button(text="Сформировать JSON-разметку бланка", size_hint_y=None, height=48)
        btn_gen.bind(on_press=self.create_blank_meta)
        layout.add_widget(btn_gen)

        self.status_lbl = Label(text="Готово к созданию бланка", size_hint_y=None, height=60)
        layout.add_widget(self.status_lbl)

        nav = BoxLayout(size_hint_y=None, height=48, spacing=6)
        b_scan = Button(text="К сканированию →")
        b_scan.bind(on_press=lambda *_: setattr(self.manager, "current", "scan"))
        b_keys = Button(text="Ключи и Диск →")
        b_keys.bind(on_press=lambda *_: setattr(self.manager, "current", "keys"))
        nav.add_widget(b_scan)
        nav.add_widget(b_keys)
        layout.add_widget(nav)

        self.add_widget(layout)

    def create_blank_meta(self, *_):
        out_dir = Path(App.get_running_app().user_data_dir) / "blanks"
        out_dir.mkdir(parents=True, exist_ok=True)
        meta = {
            "source": "AutoCT_Mobile",
            "variant": self.var_input.text.strip() or "1",
            "part_a_count": int(self.a_input.text or 0),
            "part_b_count": int(self.b_input.text or 0),
            "page_size_pt": [595.2756, 841.8898],
            "questions": [],
        }
        out_file = out_dir / f"blank_var_{meta['variant']}.json"
        out_file.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        self.status_lbl.text = f"Сохранено: {out_file.name}"


class ScanScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=10, spacing=8)
        self.camera = Camera(play=True, resolution=(1280, 720))
        layout.add_widget(self.camera)

        btn_snap = Button(text="Сделать снимок и проверить бланк", size_hint_y=None, height=50)
        btn_snap.bind(on_press=self.capture_and_scan)
        layout.add_widget(btn_snap)

        self.res_lbl = Label(text="Наведите камеру на бланк", size_hint_y=None, height=64)
        layout.add_widget(self.res_lbl)

        btn_back = Button(text="← Назад к бланкам", size_hint_y=None, height=44)
        btn_back.bind(on_press=lambda *_: setattr(self.manager, "current", "blank"))
        layout.add_widget(btn_back)
        self.add_widget(layout)

    def capture_and_scan(self, *_):
        out_dir = Path(App.get_running_app().user_data_dir) / "scans"
        out_dir.mkdir(parents=True, exist_ok=True)
        photo_path = out_dir / "last_scan.png"
        self.camera.export_to_png(str(photo_path))
        self.res_lbl.text = f"Снимок сохранён: {photo_path.name}. Проверьте ключи на соседней вкладке."


class KeysDriveScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        layout = BoxLayout(orientation="vertical", padding=12, spacing=8)
        layout.add_widget(Label(text="Ключи и Google Диск", size_hint_y=None, height=36))

        self.keys_box = TextInput(
            text="1 - 2\n2 - 1, 4\nБ1 - 1944",
            hint_text="Введите ключи (по одному вопросу на строку)",
            size_hint_y=0.5,
        )
        layout.add_widget(self.keys_box)

        self.drive_url_input = TextInput(
            hint_text="Вставьте ссылку или Folder ID папки Google Диска",
            multiline=False,
            size_hint_y=None,
            height=44,
        )
        layout.add_widget(self.drive_url_input)

        btn_save_keys = Button(text="Сохранить ключи локально", size_hint_y=None, height=46)
        btn_save_keys.bind(on_press=self.save_keys)
        layout.add_widget(btn_save_keys)

        self.info_lbl = Label(text="Ключи не сохранены", size_hint_y=None, height=54)
        layout.add_widget(self.info_lbl)

        btn_back = Button(text="← Назад к бланкам", size_hint_y=None, height=44)
        btn_back.bind(on_press=lambda *_: setattr(self.manager, "current", "blank"))
        layout.add_widget(btn_back)
        self.add_widget(layout)

    def save_keys(self, *_):
        out_dir = Path(App.get_running_app().user_data_dir) / "keys"
        out_dir.mkdir(parents=True, exist_ok=True)
        p = out_dir / "current_keys.txt"
        p.write_text(self.keys_box.text, encoding="utf-8")
        self.info_lbl.text = f"Сохранено ключей: {len(self.keys_box.text.splitlines())} строк"


class AutoCTMobileApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(BlankScreen(name="blank"))
        sm.add_widget(ScanScreen(name="scan"))
        sm.add_widget(KeysDriveScreen(name="keys"))
        return sm


if __name__ == "__main__":
    AutoCTMobileApp().run()
