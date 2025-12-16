import logging
from typing import List  # Import yang diperlukan
from models import Product

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(name)s - %(message)s'
)
logger = logging.getLogger('REPOSITORY')

class ProductRepository:
    """Repository untuk mengakses data produk.
    
    Responsibilities:
    - Mengelola data produk (simulasi database)
    - Menyediakan akses data ke lapisan service
    """
    
    def __init__(self):
        """Inisialisasi repository dengan data dummy."""
        # Data hardcoded untuk simulasi
        self._products = {
            "P001": Product(id="P001", name="Laptop Gaming", price=15000000),
            "P002": Product(id="P002", name="Mouse Wireless", price=250000),
            "P003": Product(id="P003", name="Keyboard Mech", price=800000),
            "P004": Product(id="P004", name="Monitor 24inch", price=1200000),
            "P005": Product(id="P005", name="Headset Gaming", price=600000),
        }
        logger.info(f"ProductRepository diinisialisasi dengan {len(self._products)} produk")

    def get_all(self) -> List[Product]:
        """Ambil semua produk yang tersedia.
        
        Returns:
            List[Product]: Daftar semua produk
        """
        products = list(self._products.values())
        logger.debug(f"Mengambil {len(products)} produk")
        return products

    def get_by_id(self, product_id: str) -> Product | None:
        """Cari produk berdasarkan ID.
        
        Args:
            product_id (str): ID produk yang dicari
            
        Returns:
            Product | None: Objek produk jika ditemukan, None jika tidak
        """
        product = self._products.get(product_id)
        if product:
            logger.debug(f"Produk ditemukan: {product_id} - {product.name}")
        else:
            logger.warning(f"Produk tidak ditemukan: {product_id}")
        return product