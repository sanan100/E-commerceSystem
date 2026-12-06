from models.user import User

class Admin(User):
    def __init__(self, name, surname, gmail, password, role="admin",
                 id=None, create_At=None):                # 1. alır
        super().__init__(name, surname, gmail, password,
                         role, id, create_At)  