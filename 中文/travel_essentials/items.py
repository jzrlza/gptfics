"""
YOUR PACKING LIST - this is the only file you need to edit.

Save it, then press "Reload list" (or F5) in the app. No restart needed.

  Add a category : add a new  "Name": [ ... ],  block inside CATEGORIES
  Add an item    : add an  item(...)  line inside a category
  Remove         : delete the block or line
  Reorder        : move it up or down (the app keeps this order)

item(name, description, images)
  name         required, unique inside its category
  description  optional; use \\n for a new line, or triple quotes
  images       optional list of file names inside the  images/  folder,
               shown in the order you write them: ["a.jpg", "b.jpg"]
"""


def item(name, description="", images=None):
    if isinstance(images, str):  # a single file name is fine too
        images = [images]
    return {"name": name, "description": description, "images": list(images or [])}


CATEGORIES = {
    "Documents": [
        item("Passport",
             "Check the expiry date: many countries require 6 months of validity.\n"
             "Keep a photo of the ID page on your phone.",
             images=["passport.png", "passport_2.png"]),
        item("Tickets and bookings",
             "Flights, hotel and transport. Save offline copies."),
        item("Travel insurance",
             "Keep the policy number and emergency phone number with you."),
    ],
    "Electronics": [
        item("Power bank",
             "Carry it in your cabin bag, never in checked luggage.\n"
             "Check your airline's capacity limit.",
             images=["power_bank.png", "power_bank_2.png"]),
        item("Universal adapter",
             "Set the plug type for your destination before you need it.",
             images=["adapter.png", "adapter_2.png", "adapter_3.png"]),
        item("Phone and charger", "Include the cable."),
    ],
    "Toiletries": [
        item("Toothbrush and toothpaste"),
        item("Liquids bag",
             "For cabin bags: containers up to 100 ml in one clear bag "
             "(rules vary by airport)."),
        item("Sunscreen"),
    ],
    "Clothing": [
        item("Light jacket", "Useful on planes and in air-conditioned rooms."),
        item("Comfortable shoes"),
        item("Socks and underwear"),
    ],
    "Health": [
        item("Personal medication",
             "Keep it in original packaging, in your cabin bag."),
        item("First aid kit", "Plasters, painkiller, antiseptic wipes."),
    ],
}
