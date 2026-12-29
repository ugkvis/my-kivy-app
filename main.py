from kivy.lang import Builder

from kivymd.app import MDApp
from kivymd.uix.screenmanager import MDScreenManager

from login_screen import LoginScreen
from home_screen import HomeScreen


class LoginApp(MDApp):
    def build(self):
        self.title = "Login App"

        # kv-файлы грузим ДО создания экранов: класс-правила из kv
        # применяются только к виджетам, созданным после загрузки правила.
        Builder.load_file("LoginScreen.kv")
        Builder.load_file("HomeScreen.kv")

        sm = MDScreenManager()
        sm.add_widget(LoginScreen(name="login_screen"))
        sm.add_widget(HomeScreen(name="home_screen"))
        sm.current = "login_screen"
        return sm


LoginApp().run()
