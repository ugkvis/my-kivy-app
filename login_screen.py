from kivymd.uix.screen import MDScreen

class LoginScreen(MDScreen):
    def process_login(self):
        email = self.ids.email_field.text.strip()
        password = self.ids.password_field.text.strip()
        status_label = self.ids.status_message
        
        if not password or not email:
            status_label.text_color = "red"
            status_label.text = "Please enter your login details"
            return
        
        home_screen = self.manager.get_screen("home_screen")
        home_screen.set_user_email(email)
        
        self.ids.email_field.text = ""
        self.ids.password_field.text = ""
        status_label.text = ""
        
        self.manager.transition.direction = "left"
        self.manager.current = "home_screen"
    
    def toggle_password_visibility(self): # Переименовано
        password_input = self.ids.password_field
        visibility_btn = self.ids.password_visibility_btn
        password_input.password = not password_input.password
        visibility_btn.icon = "eye-off" if password_input.password else "eye"