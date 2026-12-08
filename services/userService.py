
from exceptions.customExceptions import ValidationError, NameAndSurnameError
from models.customer import Customer
from models.order import Order
 
 
class UserService:
    
 
    def __init__(self, user_repo, order_repo=None):
        self.user_repo = user_repo
        self.order_repo = order_repo
 
    
    def _customers(self):
        return [Customer.from_dict(d) for d in self.user_repo.get_all()
                if d.get("role") == "customer"]
 
    def _save(self, user):
        self.user_repo.update(user.id, user.to_dict())
 
    
    def get_all_customers(self, admin=None):
        """Admin.manage_users() bu adla çağirir."""
        return self._customers()
 
    def getCustomerById(self, customerId):
        for c in self._customers():
            if c.id == customerId:
                return c
        raise ValidationError("Customer tapilmadi")
 
    def getCustomerByGmail(self, gmail):
        gmail = (gmail or "").strip().lower()
        for c in self._customers():
            if c.gmail.lower() == gmail:
                return c
        raise ValidationError("Customer tapilmadi")
 
    def getCustomerOrders(self, customerId):
        self.getCustomerById(customerId)
        return [Order.from_dict(d) for d in self.order_repo.get_all()
                if d["customerId"] == customerId]
 
    def blockCustomer(self, customerId):
        customer = self.getCustomerById(customerId)    
        if customer.is_blocked:
            raise ValidationError("Customer artiq bloklanb")
        customer.is_blocked = True
        self._save(customer)                           
        return customer
 
    def unblockCustomer(self, customerId):
        customer = self.getCustomerById(customerId)
        if not customer.is_blocked:
            raise ValidationError("Customer bloklanmayib")
        customer.is_blocked = False
        self._save(customer)
        return customer
 
    
    def updateName(self, customer, name):
        NameAndSurnameError.check(name, customer.surname)
        customer.name = name.strip()
        self._save(customer)
 
    def updateSurname(self, customer, surname):
        NameAndSurnameError.check(customer.name, surname)
        customer.surname = surname.strip()
        self._save(customer)
 
    def changePassword(self, customer, oldPassword, newPassword):
        customer.change_password(oldPassword, newPassword)  
        self._save(customer)
 