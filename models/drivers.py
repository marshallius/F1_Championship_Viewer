DRIVERS = {
    "Verstappen": "Red Bull",
    "Hadjar": "Red Bull",

    "Leclerc": "Ferrari",
    "Hamilton": "Ferrari",

    "Norris": "McLaren",
    "Piastri": "McLaren",

    "Russell": "Mercedes",
    "Antonelli": "Mercedes",

    "Alonso": "Aston Martin",
    "Cpt. Franz Hermann": "Aston Martin",

    "Gasly": "Alpine",
    "Colapinto": "Alpine",

    # Ocon zůstává v historických statistikách, od 12. závodu ho nahrazuje Raciik53.
    "Ocon": "Haas",
    "Bearman": "Haas",
    "Raciik53": "Haas",

    "Albon": "Williams",
    "Sainz": "Williams",

    "Luky ladič ^^": "Audi",
    "Bortoleto": "Audi",

    "Lawson": "Racing Bulls",
    "Lindblad": "Racing Bulls",

    "Perez": "Cadillac",
    "Marshall": "Cadillac"
}

# Aktuální startovní pole od 12. závodu. Ocon zůstává pouze v historickém seznamu.
ACTIVE_DRIVERS = tuple(driver for driver in DRIVERS if driver != "Ocon")
GRID_SIZE = 22
