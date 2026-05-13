def format_currency(value):
    try:
        value = float(value)
    except:
        return "₹0"

    return f"₹{value:,.2f}"