from utils.helpers import unikalID,createAt

class User:
    def __init__(self,name,surname,gmail,password_hash,role = "customer", id=None, create_At=None):
        self.name = name
        self.surname = surname
        self.gmail = gmail
        self.role = role
        self.password_hash = password_hash
        self.id = id or unikalID()
        self.create_At = create_At or createAt() 

    def getFullNAme(self):
        return f"NAME: {self.name} SURNAME: {self.surname}"
    
    def to_dict(self):
        return {
            "name": self.name,
            "surname": self.surname,
            "gmail": self.gmail,
            "password_hash": self.password_hash,
            "role": self.role,
            "id": self.id,
            "create_At": self.create_At,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(**data)

    def __str__(self):
        return (f"NAME: {self.name}\nSURNAME: {self.surname}\n"
                f"GMAIL: {self.gmail}\nROLE: {self.role}\n"
                f"ID: {self.id}\nCREATED AT: {self.create_At}")
   