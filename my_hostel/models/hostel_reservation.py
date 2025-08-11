from odoo import fields, models

class HostelReservation(models.Model):
    _name = 'hostel.reservation'
    _description = 'Reserva de Hostal'

    name = fields.Char(string="Código de Reserva", required=True)
    hostel_id = fields.Many2one('hostel.hostel', string="Hostal", required=True, ondelete="cascade", help="Seleccionar habitación del hostal",domain="[('state', '=', True)]")
    partner_id = fields.Many2one('res.partner', string="Cliente", required=True, delegate=True, ondelete='cascade')
    check_in = fields.Date(string="Fecha de ingreso", required=True, default=fields.Datetime.today)
    check_out = fields.Date(string="Fecha de salida", required=True, default=fields.Datetime.today)
    confirmed = fields.Boolean(string="Confirmado", default=False)

    
