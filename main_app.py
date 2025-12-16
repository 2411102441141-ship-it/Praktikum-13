import logging
from repositories import ProductRepository
from services import (
    IPaymentProcessor, 
    ShoppingCart, 
    CashPayment, 
    CreditCardPayment, 
    DebitCardPayment
)
from models import Product

# Setup logging
logger = logging.getLogger('POS_APP')

class PosApp:
    """Kelas utama sebagai Orchestrator untuk aplikasi POS.
    
    Prinsip DI: Menerima dependencies melalui constructor.
    Tanggung jawab: Mengkoordinasi alur aplikasi.
    """
    
    def __init__(self, repository: ProductRepository, payment_processor: IPaymentProcessor):
        """Inisialisasi aplikasi POS dengan Dependency Injection.
        
        Args:
            repository (ProductRepository): Repository untuk akses data
            payment_processor (IPaymentProcessor): Processor untuk pembayaran
        """
        self.repository = repository
        self.payment_processor = payment_processor
        self.cart = ShoppingCart()
        logger.info("🎉 Aplikasi POS diinisialisasi")
        logger.info(f"   Payment processor: {type(payment_processor).__name__}")
    
    def _display_menu(self) -> None:
        """Tampilkan menu produk yang tersedia."""
        products = self.repository.get_all()
        
        if not products:
            logger.info("📭 Tidak ada produk yang tersedia")
            return
        
        logger.info("\n" + "=" * 50)
        logger.info("🛒 DAFTAR PRODUK")
        logger.info("=" * 50)
        
        for i, product in enumerate(products, 1):
            logger.info(f"{i:2}. [{product.id}] {product.name:20} - Rp{product.price:>12,.0f}")
        
        logger.info("=" * 50)
    
    def _display_cart_summary(self) -> None:
        """Tampilkan ringkasan isi keranjang."""
        if self.cart.is_empty():
            logger.info("🛒 Keranjang kosong")
            return
        
        items = self.cart.get_items()
        
        logger.info("\n" + "-" * 50)
        logger.info("📋 RINGKASAN KERANJANG")
        logger.info("-" * 50)
        
        for item in items:
            logger.info(f"   {item.product.name:20} x{item.quantity:2} = Rp{item.subtotal:>12,.0f}")
        
        logger.info("-" * 50)
        logger.info(f"   Total Item: {self.cart.item_count}")
        logger.info(f"💵 TOTAL HARGA: Rp{self.cart.total_price:>12,.0f}")
        logger.info("-" * 50)
    
    def _handle_add_item(self) -> None:
        """Handle penambahan item ke keranjang."""
        # Tampilkan produk dulu
        self._display_menu()
        
        # Input produk
        product_id = input("\n🎯 Masukkan ID Produk: ").strip().upper()
        product = self.repository.get_by_id(product_id)
        
        if not product:
            logger.warning(f"❌ Produk dengan ID '{product_id}' tidak ditemukan")
            return
        
        # Input jumlah
        try:
            quantity_input = input(f"📦 Jumlah {product.name} (default 1): ").strip()
            quantity = int(quantity_input) if quantity_input else 1
            
            if quantity <= 0:
                logger.error("❌ Jumlah harus lebih dari 0")
                return
                
            self.cart.add_item(product, quantity)
            logger.info(f"✅ {quantity}x {product.name} ditambahkan ke keranjang")
            
        except ValueError:
            logger.error("❌ Jumlah tidak valid. Harus angka.")
    
    def _handle_remove_item(self) -> None:
        """Handle penghapusan item dari keranjang."""
        if self.cart.is_empty():
            logger.warning("🛒 Keranjang kosong, tidak ada yang bisa dihapus")
            return
        
        self._display_cart_summary()
        
        product_id = input("\n🗑️  Masukkan ID Produk yang akan dihapus: ").strip().upper()
        
        # Cek apakah produk ada di keranjang
        items = self.cart.get_items()
        item_in_cart = next((item for item in items if item.product.id == product_id), None)
        
        if not item_in_cart:
            logger.warning(f"❌ Produk {product_id} tidak ditemukan di keranjang")
            return
        
        # Tampilkan opsi
        print(f"\nProduk: {item_in_cart.product.name}")
        print(f"Jumlah di keranjang: {item_in_cart.quantity}")
        print("\n1. Hapus beberapa")
        print("2. Hapus semua")
        
        choice = input("Pilihan (1/2): ").strip()
        
        if choice == "1":
            try:
                quantity = int(input("Jumlah yang akan dihapus: "))
                if 0 < quantity <= item_in_cart.quantity:
                    self.cart.remove_item(product_id, quantity)
                else:
                    logger.error("❌ Jumlah tidak valid")
            except ValueError:
                logger.error("❌ Input tidak valid")
        elif choice == "2":
            self.cart.remove_item(product_id)
        else:
            logger.error("❌ Pilihan tidak valid")
    
    def _handle_checkout(self) -> None:
        """Handle proses checkout."""
        if self.cart.is_empty():
            logger.warning("🛒 Keranjang kosong, tidak bisa checkout")
            return
        
        # Tampilkan ringkasan
        self._display_cart_summary()
        
        total = self.cart.total_price
        logger.info(f"\n💰 TOTAL YANG HARUS DIBAYAR: Rp{total:,.0f}")
        
        # Konfirmasi checkout
        confirm = input("\n✅ Konfirmasi checkout? (y/n): ").strip().lower()
        if confirm != 'y':
            logger.info("❌ Checkout dibatalkan")
            return
        
        # Proses pembayaran
        logger.info("\n💳 MEMPROSES PEMBAYARAN...")
        success = self._payment_processor.process(total)
        
        if success:
            # Tampilkan struk
            self._print_receipt()
            
            # Reset keranjang
            old_cart = self.cart
            self.cart = ShoppingCart()
            
            logger.info("🎊 TRANSAKSI BERHASIL!")
            logger.info(f"   Total transaksi: Rp{total:,.0f}")
            logger.info(f"   Item terjual: {old_cart.item_count}")
        else:
            logger.error("💥 TRANSAKSI GAGAL!")
            logger.error("   Silakan coba metode pembayaran lain")
    
    def _print_receipt(self) -> None:
        """Cetak struk pembelian."""
        items = self.cart.get_items()
        
        logger.info("\n" + "=" * 50)
        logger.info("🧾 STRUK PEMBELIAN")
        logger.info("=" * 50)
        logger.info(f"Metode Pembayaran: {type(self.payment_processor).__name__}")
        logger.info("-" * 50)
        
        for item in items:
            logger.info(f"{item.product.name:20} x{item.quantity:2} @ Rp{item.product.price:>8,.0f}")
            logger.info(f"  {'Subtotal:':28} Rp{item.subtotal:>12,.0f}")
        
        logger.info("-" * 50)
        logger.info(f"{'TOTAL:':30} Rp{self.cart.total_price:>12,.0f}")
        logger.info("=" * 50)
        logger.info("     TERIMA KASIH ATAS PEMBELIAN ANDA!")
        logger.info("=" * 50)

# ============================================
# MAIN ENTRY POINT & ORCHESTRATION
# ============================================
def select_payment_method() -> IPaymentProcessor:
    """Pilih metode pembayaran berdasarkan input user.
    
    Returns:
        IPaymentProcessor: Objek processor pembayaran
    """
    print("\n" + "=" * 50)
    print("💳 PILIH METODE PEMBAYARAN")
    print("=" * 50)
    print("1. Tunai (Cash)")
    print("2. Kartu Kredit")
    print("3. Kartu Debit (Challenge OCP/DIP)")
    print("=" * 50)
    
    while True:
        choice = input("Pilih metode (1-3): ").strip()
        
        if choice == "1":
            return CashPayment()
        elif choice == "2":
            card_num = input("Masukkan 4 digit terakhir kartu: ").strip()
            return CreditCardPayment(f"****-****-****-{card_num}")
        elif choice == "3":
            print("Pilihan bank:")
            print("  a. BCA")
            print("  b. BRI")
            print("  c. Mandiri")
            bank_choice = input("Pilih bank (a-c): ").strip().lower()
            
            banks = {"a": "BCA", "b": "BRI", "c": "Mandiri"}
            bank_name = banks.get(bank_choice, "BCA")
            
            acc_num = input(f"Masukkan 3 digit terakhir rekening {bank_name}: ").strip()
            return DebitCardPayment(bank_name, f"xxx-xxx-{acc_num}")
        else:
            print("❌ Pilihan tidak valid. Silakan pilih 1-3.")

def main():
    """Fungsi utama untuk menjalankan aplikasi POS."""
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(name)s - %(levelname)s - %(message)s'
    )
    
    logger.info("🚀 MEMULAI APLIKASI POS SISTEM KASIR")
    logger.info("=" * 50)
    
    # 1. Instantiate Lapisan Data
    logger.info("📂 Menginisialisasi repository...")
    repo = ProductRepository()
    
    # 2. Pilih metode pembayaran
    payment_method = select_payment_method()
    
    # 3. Inject Dependencies ke Aplikasi Utama
    logger.info("🔧 Menginisialisasi aplikasi POS...")
    app = PosApp(repository=repo, payment_processor=payment_method)
    
    # 4. Main loop CLI
    while True:
        print("\n" + "=" * 50)
        print("🏪 POS SYSTEM - MAIN MENU")
        print("=" * 50)
        print("1. 📋 Tampilkan Produk")
        print("2. 🛒 Tampilkan Keranjang")
        print("3. ➕ Tambah ke Keranjang")
        print("4. ➖ Hapus dari Keranjang")
        print("5. 🧹 Kosongkan Keranjang")
        print("6. 💳 Checkout")
        print("7. 🔄 Ganti Metode Pembayaran")
        print("8. 🚪 Keluar")
        print("=" * 50)
        
        choice = input("Pilih opsi (1-8): ").strip()
        
        if choice == "1":
            app._display_menu()
        elif choice == "2":
            app._display_cart_summary()
        elif choice == "3":
            app._handle_add_item()
        elif choice == "4":
            app._handle_remove_item()
        elif choice == "5":
            app.cart.clear()
            logger.info("✅ Keranjang telah dikosongkan")
        elif choice == "6":
            app._handle_checkout()
        elif choice == "7":
            payment_method = select_payment_method()
            app.payment_processor = payment_method
            logger.info(f"✅ Metode pembayaran diganti ke {type(payment_method).__name__}")
        elif choice == "8":
            logger.info("👋 Aplikasi dihentikan. Terima kasih!")
            break
        else:
            logger.warning("❌ Pilihan tidak valid. Silakan pilih 1-8.")

if __name__ == "__main__":
    main()