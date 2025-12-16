from dataclasses import dataclass
from typing import List

@dataclass
class Product:
    """Model untuk produk."""
    id: str
    name: str
    price: float

@dataclass
class CartItem:
    """Model untuk item dalam keranjang."""
    product: Product
    quantity: int

    @property
    def subtotal(self) -> float:
        """Hitung subtotal untuk item ini."""
        return self.product.price * self.quantity