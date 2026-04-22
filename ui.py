import customtkinter as ctk
from PIL import Image
import threading
import time

# Branding Colors
BG_COLOR = "#0A1628"        # Dark Navy
CARD_COLOR = "#12243A"      # Panel BG
ACCENT_ORANGE = "#F26522"   # Primary
ACCENT_BLUE = "#1A6FC4"     # Secondary
TEXT_WHITE = "#FFFFFF"
TEXT_GRAY = "#B0BEC5"

CURRENCIES = {
    "EUR": {"flag": "🇪🇺", "symbol": "€", "name": "Euro"},
    "USD": {"flag": "🇺🇸", "symbol": "$", "name": "US Dollar"},
    "MDL": {"flag": "🇲🇩", "symbol": "L", "name": "Moldovan Leu"},
    "RON": {"flag": "🇷🇴", "symbol": "lei", "name": "Romanian Leu"},
    "UAH": {"flag": "🇺🇦", "symbol": "₴", "name": "Ukrainian Hryvnia"},
    "GBP": {"flag": "🇬🇧", "symbol": "£", "name": "British Pound"},
    "CHF": {"flag": "🇨🇭", "symbol": "Fr", "name": "Swiss Franc"}
}

class FXConverterUI(ctk.CTk):
    def __init__(self, api_logic):
        super().__init__()
        self.api = api_logic
        
        # Window Setup
        self.title("Allied Testing - FX Converter")
        self.geometry("800x700")
        self.configure(fg_color=BG_COLOR)
        
        # State
        self.rates = {}
        self.last_updated = "Never"
        self.is_loading = False
        
        # Main Layout
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        self.create_header()
        self.create_main_card()
        self.create_rates_table()
        self.create_footer()
        
        # Bindings
        self.bind("<Return>", lambda e: self.perform_conversion())
        
        # Initial Data Fetch
        self.refresh_rates()

    def create_header(self):
        header_frame = ctk.CTkFrame(self, fg_color="transparent", height=80)
        header_frame.grid(row=0, column=0, sticky="ew", padx=30, pady=(20, 0))
        
        # Logo Text
        logo_label = ctk.CTkLabel(
            header_frame, 
            text="Allied Testing", 
            font=("Segoe UI", 24, "bold"),
            text_color=TEXT_WHITE
        )
        logo_label.pack(side="left")
        
        # Orange Underline (decorative)
        underline = ctk.CTkFrame(header_frame, height=3, fg_color=ACCENT_ORANGE, width=150)
        underline.place(x=0, y=35)
        
        # App Title
        title_label = ctk.CTkLabel(
            header_frame, 
            text="FX Converter", 
            font=("Segoe UI", 24),
            text_color=ACCENT_ORANGE
        )
        title_label.pack(side="right")

    def create_main_card(self):
        # Main card container with subtle "glow" effect simulated by a border color
        self.card = ctk.CTkFrame(
            self, 
            fg_color=CARD_COLOR, 
            corner_radius=12,
            border_width=1,
            border_color=ACCENT_ORANGE
        )
        self.card.grid(row=1, column=0, padx=50, pady=20, sticky="nsew")
        self.card.grid_columnconfigure((0, 2), weight=1)
        
        # Decorative Diamond Motif
        diamond = ctk.CTkLabel(self.card, text="◆", font=("Segoe UI", 40), text_color=ACCENT_ORANGE)
        diamond.place(relx=0.5, rely=0.05, anchor="center")

        # Input Section
        input_label = ctk.CTkLabel(self.card, text="Amount to Convert", font=("Segoe UI", 12), text_color=TEXT_GRAY)
        input_label.grid(row=0, column=0, columnspan=3, pady=(40, 5))
        
        self.amount_entry = ctk.CTkEntry(
            self.card, 
            placeholder_text="1,000.00", 
            height=60, 
            font=("Segoe UI", 24, "bold"),
            justify="center",
            corner_radius=12,
            fg_color=BG_COLOR,
            border_color=ACCENT_BLUE
        )
        self.amount_entry.grid(row=1, column=0, columnspan=3, padx=40, pady=10, sticky="ew")

        # Selectors
        self.from_var = ctk.StringVar(value="USD")
        self.to_var = ctk.StringVar(value="MDL")
        
        dropdown_options = [f"{v['flag']} {v['symbol']} {v['name']}" for k, v in CURRENCIES.items()]
        self.cur_map = {f"{v['flag']} {v['symbol']} {v['name']}": k for k, v in CURRENCIES.items()}
        self.cur_rev_map = {k: f"{v['flag']} {v['symbol']} {v['name']}" for k, v in CURRENCIES.items()}

        # FROM Dropdown
        from_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        from_frame.grid(row=2, column=0, padx=40, pady=20, sticky="ew")
        ctk.CTkLabel(from_frame, text="FROM", font=("Segoe UI", 10, "bold"), text_color=TEXT_GRAY).pack(anchor="w")
        self.from_menu = ctk.CTkOptionMenu(
            from_frame, 
            values=dropdown_options,
            command=self.on_currency_change,
            fg_color=BG_COLOR,
            button_color=ACCENT_BLUE,
            corner_radius=12,
            height=40
        )
        self.from_menu.set(self.cur_rev_map["USD"])
        self.from_menu.pack(fill="x", pady=5)

        # Swap Button
        self.swap_btn = ctk.CTkButton(
            self.card, 
            text="↕", 
            width=50, 
            height=50, 
            font=("Segoe UI", 20),
            fg_color=BG_COLOR,
            hover_color=ACCENT_BLUE,
            corner_radius=25, # Circle
            command=self.swap_currencies
        )
        self.swap_btn.grid(row=2, column=1)

        # TO Dropdown
        to_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        to_frame.grid(row=2, column=2, padx=40, pady=20, sticky="ew")
        ctk.CTkLabel(to_frame, text="TO", font=("Segoe UI", 10, "bold"), text_color=TEXT_GRAY).pack(anchor="w")
        self.to_menu = ctk.CTkOptionMenu(
            to_frame, 
            values=dropdown_options,
            fg_color=BG_COLOR,
            button_color=ACCENT_BLUE,
            corner_radius=12,
            height=40
        )
        self.to_menu.set(self.cur_rev_map["MDL"])
        self.to_menu.pack(fill="x", pady=5)

        # Convert Button
        self.convert_btn = ctk.CTkButton(
            self.card, 
            text="CONVERT", 
            font=("Segoe UI", 16, "bold"),
            fg_color=ACCENT_ORANGE,
            hover_color="#D35400",
            height=50,
            corner_radius=12,
            command=self.perform_conversion
        )
        self.convert_btn.grid(row=3, column=0, columnspan=3, padx=40, pady=20, sticky="ew")

        # Result Display
        self.result_label = ctk.CTkLabel(
            self.card, 
            text="= 🇲🇩 L 0.00", 
            font=("Segoe UI", 36, "bold"),
            text_color=TEXT_WHITE
        )
        self.result_label.grid(row=4, column=0, columnspan=3, pady=(10, 0))
        
        self.rate_info_label = ctk.CTkLabel(
            self.card, 
            text="1 USD = 17.84 MDL", 
            font=("Segoe UI", 12),
            text_color=TEXT_GRAY
        )
        self.rate_info_label.grid(row=5, column=0, columnspan=3, pady=(0, 20))

    def create_rates_table(self):
        self.table_card = ctk.CTkFrame(self, fg_color=CARD_COLOR, corner_radius=12)
        self.table_card.grid(row=2, column=0, padx=50, pady=(0, 20), sticky="nsew")
        
        ctk.CTkLabel(self.table_card, text="All Rates", font=("Segoe UI", 14, "bold"), text_color=TEXT_GRAY).pack(pady=10)
        
        self.table_container = ctk.CTkFrame(self.table_card, fg_color="transparent")
        self.table_container.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Initial table setup
        self.update_rates_table()

    def create_footer(self):
        footer_frame = ctk.CTkFrame(self, fg_color="transparent", height=40)
        footer_frame.grid(row=3, column=0, sticky="ew", padx=30, pady=10)
        
        ctk.CTkLabel(
            footer_frame, 
            text="Powered by ExchangeRate-API · Allied Testing Internal Tool", 
            font=("Segoe UI", 10),
            text_color=TEXT_GRAY
        ).pack(side="left")
        
        self.timestamp_label = ctk.CTkLabel(
            footer_frame, 
            text="Last Update: Never", 
            font=("Segoe UI", 10),
            text_color=TEXT_GRAY
        )
        self.timestamp_label.pack(side="right", padx=10)
        
        self.refresh_btn = ctk.CTkButton(
            footer_frame, 
            text="🔄 Refresh", 
            width=80, 
            height=28, 
            fg_color=ACCENT_ORANGE,
            corner_radius=8,
            command=self.refresh_rates
        )
        self.refresh_btn.pack(side="right")

    # --- Logic ---

    def on_currency_change(self, val):
        self.update_rates_table()

    def swap_currencies(self):
        from_val = self.from_menu.get()
        to_val = self.to_menu.get()
        self.from_menu.set(to_val)
        self.to_menu.set(from_val)
        self.perform_conversion()

    def refresh_rates(self):
        if self.is_loading: return
        
        self.is_loading = True
        self.refresh_btn.configure(text="Loading...")
        
        def fetch():
            base = self.cur_map[self.from_menu.get()]
            rates, status = self.api.fetch_rates(base)
            
            self.after(0, lambda: self.handle_fetch_result(rates, status))

        threading.Thread(target=fetch, daemon=True).start()

    def handle_fetch_result(self, rates, status):
        self.is_loading = False
        self.refresh_btn.configure(text="🔄 Refresh")
        
        if rates:
            self.rates = rates
            self.last_updated = time.strftime("%H:%M:%S")
            self.timestamp_label.configure(text=f"Last Update: {self.last_updated}")
            self.update_rates_table()
            self.perform_conversion()
        else:
            self.show_error_banner(status)

    def show_error_banner(self, message):
        banner = ctk.CTkFrame(self, fg_color=ACCENT_ORANGE, corner_radius=0, height=30)
        banner.place(relx=0, rely=0, relwidth=1)
        lbl = ctk.CTkLabel(banner, text=f"⚠️ ERROR: {message}", text_color=TEXT_WHITE, font=("Segoe UI", 12, "bold"))
        lbl.pack(pady=5)
        self.after(5000, banner.destroy)

    def perform_conversion(self):
        try:
            amount_str = self.amount_entry.get().replace(",", "")
            amount = float(amount_str) if amount_str else 0.0
        except ValueError:
            self.show_error_banner("Invalid Amount")
            return

        from_cur = self.cur_map[self.from_menu.get()]
        to_cur = self.cur_map[self.to_menu.get()]
        
        result = self.api.convert(amount, from_cur, to_cur, self.rates)
        
        if result is not None:
            # Info update
            rate_1 = self.api.convert(1, from_cur, to_cur, self.rates)
            self.rate_info_label.configure(text=f"1 {from_cur} = {self.api.format_currency(rate_1)} {to_cur}")
            
            # Animation for result
            self.animate_count_up(result, CURRENCIES[to_cur])

    def animate_count_up(self, target, cur_info):
        # Count up effect over 0.3s
        steps = 10
        increment = target / steps
        
        def step(current, count):
            if count < steps:
                formatted = self.api.format_currency(current)
                self.result_label.configure(text=f"= {cur_info['flag']} {cur_info['symbol']} {formatted}")
                self.after(30, lambda: step(current + increment, count + 1))
            else:
                formatted = self.api.format_currency(target)
                self.result_label.configure(text=f"= {cur_info['flag']} {cur_info['symbol']} {formatted}")
        
        step(0, 0)

    def update_rates_table(self):
        # Clear container
        for child in self.table_container.winfo_children():
            child.destroy()
            
        base = self.cur_map[self.from_menu.get()]
        
        # Header
        h_frame = ctk.CTkFrame(self.table_container, fg_color="transparent")
        h_frame.pack(fill="x")
        ctk.CTkLabel(h_frame, text="Currency", width=200, anchor="w", text_color=TEXT_GRAY).pack(side="left", padx=10)
        ctk.CTkLabel(h_frame, text="Rate", width=200, anchor="e", text_color=TEXT_GRAY).pack(side="right", padx=10)

        # Rows
        for i, (code, info) in enumerate(CURRENCIES.items()):
            row_color = CARD_COLOR if i % 2 == 0 else BG_COLOR
            row = ctk.CTkFrame(self.table_container, fg_color=row_color, height=35)
            row.pack(fill="x", pady=1)
            
            rate = self.rates.get(code, 0)
            rate_text = self.api.format_currency(rate) if rate else "---"
            
            ctk.CTkLabel(row, text=f"{info['flag']} {code} - {info['name']}", anchor="w", text_color=TEXT_WHITE).pack(side="left", padx=10)
            ctk.CTkLabel(row, text=rate_text, anchor="e", text_color=ACCENT_BLUE, font=("Segoe UI", 12, "bold")).pack(side="right", padx=10)
