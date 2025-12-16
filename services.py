import logging
from abc import ABC, abstractmethod
from typing import List
from models import Product, CartItem

# Setup logging
logger = logging.getLogger('SERVICES')

# ============================================
# ABSTRACTION (DIP/OCP) - Sesi 11
# ============================================
class IPaymentProcessor(ABC):
    """Interface/abstract class untuk semua processor pembayaran.
    
    Prinsip DIP: Modul tingkat tinggi tidak bergantung pada modul tingkat rendah,
    keduanya bergantung pada abstraksi.
    """
    
    @abstractmethod
    def process(self, amount: float) -> bool:
        """Proses pembayaran dengan jumlah tertentu.
        
        Args:
            amount (float): Jumlah yang harus dibayar
            
        Returns:
            bool: True jika pembayaran berhasil, False jika gagal
        """
        pass

# ============================================
# CONCRETE IMPLEMENTATIONS - Sesi 11
# ============================================
class CashPayment(IPaymentProcessor):
    """Implementasi pembayaran tunai."""
    
    def process(self, amount: float) -> bool:
        """Proses pembayaran tunai.
        
        Args:
            amount (float): Jumlah pembayaran
            
        Returns:
            bool: True jika berhasil
        """
        logger.info(f"✅ Menerima pembayaran TUNAI sebesar: Rp{amount:,.0f}")
        # Simulasi validasi tunai selalu berhasil
        return True

class CreditCardPayment(IPaymentProcessor):
    """Implementasi pembayaran kartu kredit."""
    
    def __init__(self, card_number: str = "****-****-****-1234"):
        self.card_number = card_number
    
    def process(self, amount: float) -> bool:
        """Proses pembayaran kartu kredit.
        
        Args:
            amount (float): Jumlah pembayaran
            
        Returns:
            bool: True jika transaksi berhasil
        """
        logger.info(f"💳 Memproses kartu kredit {self.card_number}")
        logger.info(f"   Jumlah: Rp{amount:,.0f}")
        # Simulasi validasi kartu kredit
        if amount > 10000000:  # Batas maksimum
            logger.warning("   Transaksi ditolak: Melebihi limit")
            return False
        logger.info("   Transaksi kartu kredit BERHASIL")
        return True

# ============================================
# CHALLENGE IMPLEMENTATION - DebitCardPayment
# ============================================
class DebitCardPayment(IPaymentProcessor):
    """Implementasi pembayaran kartu debit (Challenge OCP/DIP)."""
    
    def __init__(self, bank_name: str = "BCA", account_number: str = "123-456-789"):
        self.bank_name = bank_name
        self.account_number = account_number
    
    def process(self, amount: float) -> bool:
        """Proses pembayaran kartu debit.
        
        Args:
            amount (float): Jumlah pembayaran
            
        Returns:
            bool: True jika saldo mencukupi
        """
        logger.info(f"🏦 Memproses kartu debit {self.bank_name}")
        logger.info(f"   No. Rekening: {self.account_number}")
        logger.info(f"   Jumlah: Rp{amount:,.0f}")
        
        # Simulasi cek saldo
        simulated_balance = 20000000  # Saldo dummy
        
        if amount <= simulated_balance:
            logger.info(f"   Saldo mencukupi (Rp{simulated_balance:,.0f})")
            logger.info("   Transaksi kartu debit BERHASIL")
            return True
        else:
            logger.warning(f"   Transaksi ditolak: Saldo tidak mencukupi")
            logger.warning(f"   Saldo: Rp{simulated_balance:,.0f}, Dibutuhkan: Rp{amount:,.0f}")
            return False

# ============================================
# BUSINESS LOGIC - ShoppingCart (SRP)
# ============================================
class ShoppingCart:
    """Kelas untuk mengelola keranjang belanja.
    
    Prinsip SRP: Hanya bertanggung jawab untuk mengelola item dalam keranjang.
    """
    
    def __init__(self):
        """Inisialisasi keranjang kosong."""
        self._items: dict[str, CartItem] = {}
        logger.debug("Keranjang belanja diinisialisasi")
    
    def add_item(self, product: Product, quantity: int = 1) -> None:
        """Tambahkan produk ke keranjang.
        
        Args:
            product (Product): Produk yang akan ditambahkan
            quantity (int): Jumlah produk, default 1
        """
        if quantity <= 0:
            logger.warning(f"Jumlah tidak valid: {quantity}")
            return
            
        if product.id in self._items:
            # Update quantity jika produk sudah ada
            self._items[product.id].quantity += quantity
        else:
            # Tambah produk baru
            self._items[product.id] = CartItem(product=product, quantity=quantity)
        
        logger.info(f"✅ Ditambahkan {quantity}x {product.name} ke keranjang")
        logger.debug(f"   Subtotal item: Rp{self._items[product.id].subtotal:,.0f}")
    
    def remove_item(self, product_id: str, quantity: int = None) -> bool:
        """Hapus atau kurangi jumlah produk dari keranjang.
        
        Args:
            product_id (str): ID produk
            quantity (int | None): Jumlah yang dihapus, None untuk hapus semua
            
        Returns:
            bool: True jika berhasil, False jika produk tidak ditemukan
        """
        if product_id not in self._items:
            logger.warning(f"Produk {product_id} tidak ditemukan di keranjang")
            return False
            
        if quantity is None or quantity >= self._items[product_id].quantity:
            # Hapus semua
            product_name = self._items[product_id].product.name
            del self._items[product_id]
            logger.info(f"❌ Dihapus semua {product_name} dari keranjang")
        else:
            # Kurangi jumlah
            self._items[product_id].quantity -= quantity
            product_name = self._items[product_id].product.name
            logger.info(f"❌ Dikurangi {quantity}x {product_name} dari keranjang")
            
        return True
    
    def get_items(self) -> List[CartItem]:
        """Dapatkan semua item dalam keranjang.
        
        Returns:
            List[CartItem]: Daftar item keranjang
        """
        return list(self._items.values())
    
    @property
    def total_price(self) -> float:
        """Hitung total harga semua item dalam keranjang.
        
        Returns:
            float: Total harga
        """
        total = sum(item.subtotal for item in self._items.values())
        return total
    
    @property
    def item_count(self) -> int:
        """Hitung total jumlah item (bukan produk unik).
        
        Returns:
            int: Total item dalam keranjang
        """
        return sum(item.quantity for item in self._items.values())
    
    def clear(self) -> None:
        """Kosongkan keranjang."""
        self._items.clear()
        logger.info("🧹 Keranjang dikosongkan")
    
    def is_empty(self) -> bool:
        """Cek apakah keranjang kosong.
        
        Returns:
            bool: True jika keranjang kosong
        """
        return len(self._items) == 0