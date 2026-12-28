# main.py
import sys
import traceback


def _show_error_window(error_text):
    """Аварийное окно на чистом Kivy: показывает traceback,
    если KivyMD не смог запуститься. Работает даже без kivymd."""
    from kivy.app import App
    from kivy.uix.scrollview import ScrollView
    from kivy.uix.gridlayout import GridLayout
    from kivy.uix.label import Label
    from kivy.core.window import Window

    Window.clearcolor = (1, 1, 1, 1)

    class CrashApp(App):
        def build(self):
            scroll = ScrollView()
            grid = GridLayout(
                cols=1, size_hint_y=None, padding=20, spacing=10
            )
            grid.bind(minimum_height=grid.setter("height"))
            label = Label(
                text=error_text,
                color=(0.7, 0, 0, 1),
                size_hint_y=None,
                halign="left",
                valign="top",
            )
            label.bind(
                width=lambda inst, w: inst.setter("text_size")(inst, (w, None))
            )
            grid.add_widget(label)
            scroll.add_widget(grid)
            return scroll

    CrashApp().run()


def run_app():
    """Основное приложение. Всё в функции, чтобы любое исключение
    при импортах и старте поймать и показать на экране."""
    from kivymd.app import MDApp
    from kivymd.uix.screenmanager import MDScreenManager

    from home_screen import HomeScreen
    from login_screen import LoginScreen

    class MainApp(MDApp):
        def build(self):
            self.theme_cls.primary_palette = "Indigo"
            self.theme_cls.theme_style = "Light"

            sm = MDScreenManager()
            sm.add_widget(LoginScreen(name="login_screen"))
            sm.add_widget(HomeScreen(name="home_screen"))
            return sm

    MainApp().run()


if __name__ == "__main__":
    try:
        run_app()
    except Exception:
        error_text = traceback.format_exc()
        # Дублируем в системный лог — видно через adb logcat
        print("APP_STARTUP_ERROR:\n" + error_text, file=sys.stderr)
        try:
            _show_error_window(error_text)
        except Exception:
            pass
