from .models import CarMake, CarModel


def initiate():
    car_data = [
        ("NISSAN", "Great cars. Japanese technology",
         [("Pathfinder", "SUV"), ("Qashqai", "SUV"), ("XTRAIL", "SUV")]),
        ("Mercedes", "Great cars. German technology",
         [("A-Class", "SUV"), ("C-Class", "SUV"), ("E-Class", "SUV")]),
        ("Audi", "Great cars. German technology",
         [("A4", "SUV"), ("A5", "SUV"), ("A6", "SUV")]),
        ("Kia", "Great cars. Korean technology",
         [("Sorrento", "SUV"), ("Carnival", "SUV"), ("Cerato", "Sedan")]),
        ("Toyota", "Great cars. Japanese technology",
         [("Corolla", "Sedan"), ("Camry", "Sedan"), ("Kluger", "SUV")]),
    ]

    for make_name, description, models in car_data:
        make = CarMake.objects.create(name=make_name, description=description)
        for model_name, car_type in models:
            CarModel.objects.create(
                car_make=make, name=model_name, type=car_type, year=2023)
