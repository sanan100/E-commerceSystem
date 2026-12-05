from utils.helpers import unikalID,createAt
from exceptions.customExceptions import PasswordError, ValidationError
from utils.validators import hash_password, verify_password
class User:
    def __init__(self,name,surname,gmail,password,role = "customer", id=None, create_At=None):
        self.name = name
        self.surname = surname
        self.gmail = gmail
        self.role = role
        self.password = password
        self.id = id or unikalID()
        self.create_At = create_At or createAt() 

    def getFullNAme(self):
        return f"NAME: {self.name} SURNAME: {self.surname}"
    
    def to_dict(self):
        return {
            "name": self.name,
            "surname": self.surname,
            "gmail": self.gmail,
            "password": self.password,
            "role": self.role,
            "id": self.id,
            "create_At": self.create_At,
        }
    def change_password(self, old_password, new_password):
        if not verify_password(old_password, self.password):
            raise ValidationError("Köhnə parol səhvdir")
        new_password = new_password.strip()
        PasswordError.check(new_password)
        self.password = hash_password(new_password)

    def get_profile(self):
        return (f"ID: {self.id}\n"
                f"Ad Soyad: {self.getFullNAme()}\n"
                f"Email: {self.gmail}\n"
                f"Rol: {self.role}\n"
                f"Yaradilib: {self.create_At}")


    @classmethod
    def from_dict(cls, data):
        return cls(**data)

    
   