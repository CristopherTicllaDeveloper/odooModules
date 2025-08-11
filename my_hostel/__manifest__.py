{
    "name": "Gestión de Hostales",
    "summary": "Administra tus hostales y sus datos de contacto",
    "description": "Este módulo permite administrar información de hostales y gestionar reservas, incluyendo dirección, contacto y ubicación.",
    "author": "Eliot Ticlla",
    "category": "Management",
    "version": "2.0",
    "application": True,
    "installable": True,
    "license": "LGPL-3",
    "depends": ["base", "mail"],
    "data": [
        "security/hostel_security.xml",
        "security/ir.model.access.csv",

        "views/hostel_views.xml",
        "views/hostel_category_views.xml",
        "views/tour_views.xml",
        "views/hostel_reservation_views.xml",
        "views/hostel_room_views.xml",
        "views/hostel_students_views.xml",
        "views/hostel_menu.xml",

        "data/decimal_precision.xml",
        "data/data.xml",
        "data/demo_data.xml",
    ],
}
