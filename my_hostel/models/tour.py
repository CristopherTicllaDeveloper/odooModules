from odoo import fields, models, api
from odoo.exceptions import ValidationError

class Tour(models.Model):
    _name = 'tour.tour'
    _description = 'Paquete Turístico'
    
    name = fields.Char("Nombre del Tour", required=True)
    descripcion = fields.Text("Descripción")
    fecha_inicio = fields.Date("Fecha de Inicio")
    fecha_fin = fields.Date("Fecha de Fin")
    precio_estimado = fields.Float("Precio Estimado")
    hotel_ids = fields.Many2many(
        'hostel.hostel',
        'tour_hotel_rel',
        'tour_id',
        'hotel_id',
        string="Hoteles Incluidos",ondelete="cascade" , domain="[('state', '=', True)]"
    )