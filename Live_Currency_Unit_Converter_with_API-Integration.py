# Import required modules
import tkinter as tk
from tkinter import ttk, messagebox
import requests

# ----------------- Functions -----------------
def fetch_exchange_rate():
    """Fetches latest exchange rates from open.er-api.com with USD as base."""
    url = "https://open.er-api.com/v6/latest/USD"
    try:
        response = requests.get(url)
        data = response.json()
        if response.status_code == 200:
            return data["rates"]
        else:
            messagebox.showerror("API Error", f"Error fetching data: {data.get('error-type', 'Unknown error')}")
            return None
    except requests.exceptions.RequestException as e:
        messagebox.showerror("Network Error", f"Error connecting to API: {e}")
        return None


def convert_currency(amount, from_currency, to_currency, rates):
    """Converts amount from one currency to another using provided rates."""
    if from_currency != "USD":
        amount = amount / rates[from_currency]  # Convert to USD first
    converted_amount = amount * rates[to_currency]
    return converted_amount


# ----------------- Units Conversion -----------------
units = {
    "Length": {"m":1,"km":1000,"cm":0.01,"mm":0.001,"mile":1609.34,"ft":0.3048},
    "Time": {"s":1,"min":60,"h":3600},
    "Speed": {"m/s":1,"km/h":0.27778,"mph":0.44704},
    "Frequency": {"Hz":1,"kHz":1e3,"MHz":1e6},
    "Weight": {"kg":1,"g":0.001,"mg":1e-6,"lb":0.453592,"oz":0.0283495}
}

def convert_unit(amount, category, from_unit, to_unit):
    """
    Convert between units in a given category.
    Correct formula: multiply by (units[from] / units[to])
    because units[...] stores the value of 1 unit in base units.
    """
    if category not in units:
        raise KeyError("Unknown unit category")
    if from_unit not in units[category] or to_unit not in units[category]:
        raise KeyError("Unknown unit in category")
    factor = units[category][from_unit] / units[category][to_unit]
    return amount * factor


# ----------------- GUI Setup -----------------
root = tk.Tk()
root.title("Currency & Unit Converter")
root.geometry("950x800")
root.resizable(False, False)

notebook = ttk.Notebook(root)
notebook.pack(expand=1, fill="both")

# ----------------- Currency Tab -----------------
currency_tab = ttk.Frame(notebook)
notebook.add(currency_tab, text="Currency Converter")

# Fetch exchange rates at startup
rates = fetch_exchange_rate()
if not rates:
    root.destroy()
    exit()

currency_list = sorted(rates.keys())

tk.Label(currency_tab, text="Amount:", font=("Arial", 12)).pack(pady=5)
amount_entry = tk.Entry(currency_tab, font=("Arial", 12))
amount_entry.pack(pady=5)

tk.Label(currency_tab, text="From Currency:", font=("Arial", 12)).pack(pady=5)
from_currency = ttk.Combobox(currency_tab, values=currency_list, font=("Arial", 12))
from_currency.current(currency_list.index("USD"))
from_currency.pack(pady=5)

tk.Label(currency_tab, text="To Currency:", font=("Arial", 12)).pack(pady=5)
to_currency = ttk.Combobox(currency_tab, values=currency_list, font=("Arial", 12))
to_currency.current(currency_list.index("EUR"))
to_currency.pack(pady=5)

result_label = tk.Label(currency_tab, text="", font=("Arial", 14, "bold"))
result_label.pack(pady=20)

tk.Label(currency_tab, text="Conversion History:", font=("Arial", 12, "bold")).pack()
history_box = tk.Listbox(currency_tab, width=60, height=10, font=("Arial", 10))
history_box.pack(pady=10)

def convert_button_click():
    try:
        amount = float(amount_entry.get())
        from_curr = from_currency.get()
        to_curr = to_currency.get()

        if from_curr not in rates or to_curr not in rates:
            messagebox.showerror("Error", "Invalid currency selected.")
            return

        converted_amount = convert_currency(amount, from_curr, to_curr, rates)

        result = f"{amount} {from_curr} = {converted_amount:.2f} {to_curr}"
        result_label.config(text=result)

        history_box.insert(tk.END, result)

    except ValueError:
        messagebox.showerror("Error", "Please enter a valid number for amount.")

tk.Button(currency_tab, text="Convert", font=("Arial", 12, "bold"),
          bg="#4CAF50", fg="white", command=convert_button_click).pack(pady=10)


# ----------------- Units Tab -----------------
unit_tab = ttk.Frame(notebook)
notebook.add(unit_tab, text="Unit Converter")

tk.Label(unit_tab, text="Amount:", font=("Arial", 12)).pack(pady=5)
unit_amount_entry = tk.Entry(unit_tab, font=("Arial", 12))
unit_amount_entry.pack(pady=5)

tk.Label(unit_tab, text="Category:", font=("Arial", 12)).pack(pady=5)
category_var = tk.StringVar(value="Length")
category_combo = ttk.Combobox(unit_tab, values=list(units.keys()), textvariable=category_var, font=("Arial", 12))
category_combo.pack(pady=5)

tk.Label(unit_tab, text="From Unit:", font=("Arial", 12)).pack(pady=5)
from_unit = ttk.Combobox(unit_tab, font=("Arial", 12))
from_unit.pack(pady=5)

tk.Label(unit_tab, text="To Unit:", font=("Arial", 12)).pack(pady=5)
to_unit = ttk.Combobox(unit_tab, font=("Arial", 12))
to_unit.pack(pady=5)

unit_result_label = tk.Label(unit_tab, text="", font=("Arial", 14, "bold"))
unit_result_label.pack(pady=20)

tk.Label(unit_tab, text="Conversion History:", font=("Arial", 12, "bold")).pack()
unit_history_box = tk.Listbox(unit_tab, width=60, height=10, font=("Arial", 10))
unit_history_box.pack(pady=10)

def update_units(event=None):
    category = category_var.get()
    unit_list = list(units.get(category, {}).keys())
    from_unit["values"] = unit_list
    to_unit["values"] = unit_list
    if unit_list:
        from_unit.current(0)
        to_unit.current(1 if len(unit_list) > 1 else 0)

category_combo.bind("<<ComboboxSelected>>", update_units)
update_units()

def convert_unit_click():
    try:
        amount = float(unit_amount_entry.get())
        category = category_var.get()
        f, t = from_unit.get(), to_unit.get()
        if not f or not t:
            messagebox.showerror("Error", "Please select both units.")
            return
        result = convert_unit(amount, category, f, t)

        result_text = f"{amount} {f} = {result:.6g} {t}"
        unit_result_label.config(text=result_text)

        unit_history_box.insert(tk.END, result_text)

    except ValueError:
        messagebox.showerror("Error", "Please enter a valid number for amount.")
    except KeyError as e:
        messagebox.showerror("Error", f"Unit conversion error: {e}")
    except Exception as e:
        messagebox.showerror("Error", f"Invalid input: {e}")

tk.Button(unit_tab, text="Convert", font=("Arial", 12, "bold"),
          bg="#2196F3", fg="white", command=convert_unit_click).pack(pady=10)


# ----------------- Credit Label -----------------
credit_label = tk.Label(root, text="Done by Project_5", font=("Arial", 10, "italic"), fg="gray")
credit_label.pack(pady=5)

# ----------------- Run the GUI -----------------
root.mainloop()
