from exceptions.customExceptions import ValidationError
from models.category import Category


class CategoryService:


    def __init__(self, category_repo, product_repo):
        self.category_repo = category_repo
        self.product_repo = product_repo

    
    @staticmethod
    def _clean(value, field):
        value = (value or "").strip()
        if not value:
            raise ValidationError(f"{field} boş ola bilməz")
        return value

    def _name_exists(self, name, exceptId=None):
        name = name.lower()
        for data in self.category_repo.get_all():
            if data["id"] != exceptId and data["name"].strip().lower() == name:
                return True
        return False

    def _get(self, categoryId):
        data = self.category_repo.get_by_id(categoryId)
        if data is None:
            raise ValidationError("Kateqoriya tapilmadi")
        return Category.from_dict(data)

    def _hasProducts(self, categoryId):
        return any(p.get("categoryId") == categoryId
                   for p in self.product_repo.get_all())

    
    def addCategory(self, name, description):
        name = self._clean(name, "Kateqoriya adi")
        description = (description or "").strip()
        if self._name_exists(name):
            raise ValidationError("Bu adi kateqoriya artiq mövcuddur")
        category = Category(name, description)
        self.category_repo.add(category.to_dict())
        return category

    
    def getAllCategories(self, onlyActive=False):
        categories = [Category.from_dict(d) for d in self.category_repo.get_all()]
        if onlyActive:
            categories = [c for c in categories if c.is_active]
        return categories

    def getCategory(self, categoryId):
        return self._get(categoryId)

    
    def updateCategory(self, categoryId, name, description):
        category = self._get(categoryId)
        name = self._clean(name, "Kateqoriya adi")
        if self._name_exists(name, exceptId=categoryId):
            raise ValidationError("Bu adli kateqoriya artiq mövcuddur")
        category.updateCategory(name, (description or "").strip())
        self.category_repo.update(category.id, category.to_dict())
        return category

    
    def deleteCategory(self, categoryId):
        self._get(categoryId)
        if self._hasProducts(categoryId):
            raise ValidationError(
                "Kateqoriyaya aid məhsullar var, birbaşa silinə bilməz")
        self.category_repo.delete(categoryId)

    def deactivateCategory(self, categoryId):
        category = self._get(categoryId)
        if self._hasProducts(categoryId):
            raise ValidationError(
                "Kateqoriyaya aid məhsullar var, deaktiv edilə bilməz")
        category.deactivate()
        self.category_repo.update(category.id, category.to_dict())
        return category

    
    def searchCategory(self, keyword):
        keyword = self._clean(keyword, "Axtariş sözü").lower()
        return [c for c in self.getAllCategories()
                if keyword in c.name.lower() or keyword in c.description.lower()]

    
    def checkCategoryExists(self, categoryId):
        """Mövcud və aktiv kateqoriya olmalidir (məhsul yaradanda istifadə üçün)."""
        category = self._get(categoryId)
        if not category.is_active:
            raise ValidationError("Kateqoriya aktiv deyil")
        return category
