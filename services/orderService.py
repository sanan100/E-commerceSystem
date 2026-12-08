
from exceptions.customExceptions import ValidationError
from models.order import Order
from models.orderitem import OrderItem
from models.product import Product
 
 
class OrderService:
    """Checkout, customer sifarişləri və admin sifariş idarəetməsi (bölmə 5.3, 8).
 
    order_repo   -> orders.json
    product_repo -> products.json
    cart_service -> CartService (səbəti oxumaq və boşaltmaq üçün)
    user_repo    -> users.json (admin siyahisinda Customer Name üçün, məcburi deyil)
    """
 
    def __init__(self, order_repo, product_repo, cart_service, user_repo=None):
        self.order_repo = order_repo
        self.product_repo = product_repo
        self.cart_service = cart_service
        self.user_repo = user_repo
 
    
    def _load_order(self, orderId):
        data = self.order_repo.get_by_id(orderId)
        if data is None:
            raise ValidationError("Sifariş tapilmadi")
        return Order.from_dict(data)
 
    def _save_order(self, order):
        self.order_repo.update(order.id, order.to_dict())
 
    @staticmethod
    def _check_status(status):
        if status not in Order.STATUSES:
            raise ValidationError("Belə status yoxdur")
 
    def _restore_stock(self, order):
        """Ləğv olunan sifarişin stokunu geri qaytarir."""
        for item in order.items:
            data = self.product_repo.get_by_id(item.productId)
            if data is None:            # məhsul sonradan silinibsə keçilir
                continue
            product = Product.from_dict(data)
            product.increaseStock(item.quantity)
            product.markUpdated()
            self.product_repo.update(product.id, product.to_dict())
 
    
    def _buildOrder(self, customer, shippingAddress):
        """Səbəti yoxlayir (boş, aktiv, stok) və hələ yazilmamiş Order qaytarir."""
        shippingAddress = (shippingAddress or "").strip()
        if not shippingAddress:
            raise ValidationError("Çatdirilma ünvani boş ola bilməz")
        cart = self.cart_service.getCart(customer)
        if not cart.items:
            raise ValidationError("Səbət boşdur")
 
        items, products = [], []
        for cartItem in cart.items:
            data = self.product_repo.get_by_id(cartItem.productId)
            if data is None:
                raise ValidationError(
                    f"'{cartItem.productName}' məhsulu artiq mövcud deyil")
            product = Product.from_dict(data)
            if not product.is_active:
                raise ValidationError(
                    f"'{product.name}' məhsulu artiq aktiv deyil")
            if cartItem.quantity > product.getStock():
                raise ValidationError(
                    f"'{product.name}' üçün stok kifayət deyil "
                    f"(stok: {product.getStock()}, səbətdə: {cartItem.quantity})")
            # snapshot: ad və qiymət sifariş anındakı məhsuldan götürülür
            items.append(OrderItem(product.id, product.name,
                                   product.getPrice(), cartItem.quantity))
            products.append(product)
        return Order(customer.id, items, shippingAddress), products
 
    def previewCheckout(self, customer, shippingAddress):
        """Təsdiqdən əvvəl göstərmək üçün: heç nə yazmir, yalniz yoxlayir."""
        order, _ = self._buildOrder(customer, shippingAddress)
        return order
 
    def checkout(self, customer, shippingAddress):
        order, products = self._buildOrder(customer, shippingAddress)
        
        oldStocks = {}
        try:
            for product, item in zip(products, order.items):
                oldStocks[product.id] = product.getStock()
                product.reduceStock(item.quantity)
                product.markUpdated()
                self.product_repo.update(product.id, product.to_dict())
            self.order_repo.add(order.to_dict())
        except Exception:
            self._rollback_stock(products, oldStocks)
            raise
        self.cart_service.clearCart(customer)
        return order
 
    def _rollback_stock(self, products, oldStocks):
        for product in products:
            if product.id in oldStocks:
                product.setStock(oldStocks[product.id])
                self.product_repo.update(product.id, product.to_dict())
 
    
    def getMyOrders(self, customer):
        return [Order.from_dict(d) for d in self.order_repo.get_all()
                if d["customerId"] == customer.id]
 
    def getMyOrder(self, customer, orderId):
        """Başqasinin sifarişi də 'tapilmadi' kimi görünür."""
        order = self._load_order(orderId)
        if order.customerId != customer.id:
            raise ValidationError("Sifariş tapilmadi")
        return order
 
    def filterMyOrdersByStatus(self, customer, status):
        self._check_status(status)
        return [o for o in self.getMyOrders(customer) if o.status == status]
 
    def cancelOrder(self, customer, orderId):
        order = self.getMyOrder(customer, orderId)
        if order.status == "Cancelled":
            raise ValidationError("Sifariş artiq ləğv edilib")
        if not order.canCustomerCancel():
            raise ValidationError(
                f"{order.status} statusunda olan sifariş ləğv edilə bilməz")
        order.changeStatus("Cancelled")
        self._restore_stock(order)
        self._save_order(order)
        return order
 
    
    def getAllOrders(self):
        return [Order.from_dict(d) for d in self.order_repo.get_all()]
 
    def get_all_orders(self, admin=None):
        """Admin.manage_orders() bu adla çağirir."""
        return self.getAllOrders()
 
    def getOrderById(self, orderId):
        return self._load_order(orderId)
 
    def filterOrdersByStatus(self, status):
        self._check_status(status)
        return [o for o in self.getAllOrders() if o.status == status]
 
    def getCustomerOrders(self, customerId):
        return [o for o in self.getAllOrders() if o.customerId == customerId]
 
    def updateStatus(self, orderId, newStatus):
        order = self._load_order(orderId)
        order.changeStatus(newStatus)   
        if newStatus == "Cancelled":    
            self._restore_stock(order)
        self._save_order(order)
        return order
 
    
    def _customerName(self, customerId):
        if self.user_repo is None:
            return customerId
        data = self.user_repo.get_by_id(customerId)
        return f"{data['name']} {data['surname']}" if data else customerId
 
    def formatOrder(self, order):
        line = "=" * 32
        parts = [line, f"Order ID: {order.id}",
                 f"Customer: {self._customerName(order.customerId)} ({order.customerId})",
                 f"Date: {order.orderDate}", f"Status: {order.status}",
                 f"Address: {order.shippingAddress}", "-" * 32]
        for item in order.items:
            parts.append(f"{item.productName}  {item.unitPrice} AZN x {item.quantity}"
                         f" = {item.getSubtotal()} AZN")
        parts += ["-" * 32, f"Total: {order.totalPrice} AZN", line]
        return "\n".join(parts)