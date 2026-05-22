from enum import Enum, auto
from engine import NLPEngine

class State(Enum):
    IDLE = auto()
    ORDERING = auto()
    CONFIRMATION = auto()
    PAYMENT = auto()

class AlatOutdoorFSM:
    def __init__(self):
        self.state = State.IDLE
        self.engine = NLPEngine()
        self.cart = []
        self.response = ""

    def get_response(self):
        return self.response
    
    def calculate_total(self):
        return sum(item["price"] * item["qty"] for item in self.cart)
    
    def get_daftar_sewa(self):
        daftar = "Daftar Sewa Anda:\n"
        for item in self.cart:
            daftar += f"- {item['item'].title()} x{item['qty']} = Rp {item['price'] * item['qty']:,}\n"
        daftar += f"\n**Total: Rp {self.calculate_total():,}**"
        return daftar

    def get_menu_text(self):
        menu = "📋 **Daftar Alat Outdoor:**\n"
        for key, val in self.engine.menu_data.items():
            menu += f"- {val['emoji']} {key.title()} (Rp {val['price']:,})\n"
        return menu
    
    def reduce_cart(self, item_to_reduce, qty_to_remove):
        found = False
        message = ""

        for item in self.cart:
            if item['item'] == item_to_reduce:
                item['qty'] -= qty_to_remove
                found = True
                if item['qty'] <= 0:
                    self.cart.remove(item)
                    message = f"❌ **{item_to_reduce.title()}** telah dihapus dari keranjang."
                else:
                    message = f"📉 **{item_to_reduce.title()}** dikurangi {qty_to_remove}. Sisa: {item['qty']}."
                break

        if not found:
            message = f"⚠️ Gagal: **{item_to_reduce.title()}** tidak ditemukan di keranjang Anda."
        return message

    def step(self, user_input=""):
        user_input = user_input.strip()
        intent = self.engine.detect_intent(user_input)
        
        if intent == "RESET_SYSTEM":
            self.__init__() 
            self.response = "Sistem telah direset. Ada yang bisa saya bantu dari awal?"
            return
        
        # LOGIKA STATE
        if self.state == State.IDLE:
            self.state = State.ORDERING
            self.response = "Halo! Mau sewa alat apa hari ini? Ketik 'menu' untuk melihat pilihan."

        elif self.state == State.ORDERING:
            if intent == "ASK_MENU":
                self.response = self.get_menu_text()

            elif intent == "CANCEL_ALL":
                self.cart = []
                self.response = "🗑️ Keranjang telah dikosongkan. Mau pesan yang lain?"

            elif intent == "REDUCE_ITEM":
                items_to_remove = self.engine.parse_order(user_input)
                if items_to_remove:
                    results = []
                    for itm in items_to_remove:
                        res = self.reduce_cart(itm['item'], itm['qty'])
                        results.append(res)
                    self.response = "\n".join(results)
                else:
                    self.response = "Item apa yang ingin dibatalkan? Contoh: *'batalkan 1 tenda'*."
            
            elif intent == "ORDER_ITEM":
                orders = self.engine.parse_order(user_input)
                for order in orders:
                    existing_item = next((i for i in self.cart if i['item'] == order['item']), None)
                    if existing_item:
                        existing_item['qty'] += order['qty']
                    else:
                        self.cart.append(order)
                self.response = f"Sip! Pesanan ditambahkan. \n\n{self.get_daftar_sewa()}\n\nAda tambahan lagi?"
            
            else:
                self.response = "Maaf, saya tidak mengerti. Ketik 'menu' untuk melihat daftar alat, atau sebutkan alat yang ingin disewa."