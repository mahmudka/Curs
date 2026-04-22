from api import CurrencyAPI
from ui import FXConverterUI
import customtkinter as ctk

def main():
    """
    Main entry point for the Allied Testing FX Converter.
    Initializes the API logic and the UI theme before launching.
    """
    
    # 1. Set global appearance
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    
    # 2. Initialize API logic
    api_logic = CurrencyAPI()
    
    # 3. Initialize UI
    app = FXConverterUI(api_logic)
    
    # 4. Start Application Loop
    print("Allied Testing FX Converter is running...")
    app.mainloop()

if __name__ == "__main__":
    main()
