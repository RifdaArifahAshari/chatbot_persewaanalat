import re

class NLPEngine:
    def __init__(self):
        self.menu_data = {
            "traking pole": {"price": 10000, "quantity": 10, "description": "Treking Pole.", "emoji": "🦯"},
            "carieer": {"price": 50000, "quantity": 5, "description": "Carieer 45-60 L.", "emoji": "🎒"},
            "tenda": {"price": 80000, "quantity": 15, "description": "Tenda 4-6 Orang.", "emoji": "⛺"},
            "kompor": {"price": 20000, "quantity": 15, "description": "Kompor portable.", "emoji": "🍳"},
            "gas": {"price": 15000, "quantity": 15, "description": "Gas hicook.", "emoji": "🛢️"},
            "meja portable": {"price": 25000, "quantity": 15, "description": "Meja portable S-XL.", "emoji": "🪑"},
            "kursi portable": {"price": 15000, "quantity": 15, "description": "Kursi portable S-XL.", "emoji": "🪑"},
        }

        # Regex Patterns
        self.re_number = r"\b(\d+)\b"
        
        # Membuat pola regex dinamis dari keys menu
        menu_keys = "|".join(self.menu_data.keys()) 
        self.re_menu = rf"\b({menu_keys})\b"
        self.re_split = r"[,.]|\bdan\b|\b&\b"

        # Regex untuk pembatalan/pengurangan 
        self.re_cancel = r"\b(batalkan semua|cancel|hapus semua|reset keranjang|kosongkan)\b"
        self.re_reduce = r"\b(kurangi|batalkan|tidak jadi|hapus)\b\s*(\d+)?\s*([a-zA-Z\s]+)?\b"

    def _parse_single_segment(self, text):
        text = text.lower().strip()
        item_match = re.search(self.re_menu, text)
        if not item_match:
            return None
        
        item_key = item_match.group(1)
        qty_match = re.search(self.re_number, text)
        qty = int(qty_match.group(1)) if qty_match else 1 
        
        return {
            "item": item_key,
            "qty": qty,
            "price": self.menu_data[item_key]["price"],
            "emoji": self.menu_data[item_key]["emoji"]
        }

    def parse_order(self, full_text):
        segments = re.split(self.re_split, full_text.lower())
        found_order = []
        for segment in segments:
            if segment.strip():
                order = self._parse_single_segment(segment)
                if order:
                    found_order.append(order)
        return found_order

    def detect_intent(self, text):
        text = text.lower()
        if re.search(r"\b(reset sistem)\b", text):
            return "RESET_SYSTEM"
        if re.search(self.re_cancel, text):
            return "CANCEL_ALL"
        if re.search(self.re_reduce, text):
            return "REDUCE_ITEM"
        if re.search(r"\b(menu|daftar|apa saja|sewa apa saja|list)\b", text):
            return "ASK_MENU"
        if self.parse_order(text):
            return "ORDER_ITEM"
        return "UNKNOWN"