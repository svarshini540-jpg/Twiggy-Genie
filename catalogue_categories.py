"""Name-based categories for the supplied catalogue; no generated dish facts."""
import re

def is_dessert(name):
    return bool(re.search(r'\b(gulab jamun|rasmalai|fruit custard|chocolate brownie|peanut chikki|rasgulla|halwa|kheer|ice cream|kulfi|jalebi|pudding|dessert)\b', name, re.I))
