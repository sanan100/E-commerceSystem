from utils.validators import validators

class User:
    def __init__(self,name,surname,gmail,password_hash,role):
        self.name = getNameAndSurname()
        self.surname = getNameAndSurname()
        self.gmail = getGmail()
        self.password = getPassword()
        self.id = unikalID()
        self.createAt = createAt()

    def getFullNAme():
        return f"NAME: {self.name}SURNAME: {self.surname}"
    
print(getFullName())