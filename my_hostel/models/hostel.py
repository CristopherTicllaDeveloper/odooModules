import logging

from odoo import fields, models, api
from odoo.exceptions import ValidationError,UserError
from odoo.tools.translate import _

_logger = logging.getLogger(__name__)

class Hostel(models.Model):
    _name = 'hostel.hostel'
    _description = "Información sobre el hostal"
    _order = "id desc, name"
    _rec_name = 'hostel_code'
    _inherit = ['mail.thread','mail.activity.mixin',"image.mixin"]

    name = fields.Char(string="Nombre del Hostal", required=True, help="Nombre del Hotel", tracking=True)
    hostel_code = fields.Char(string="Código", required=True, tracking=True)
    description = fields.Text(string="Descripción", tracking=True)
    street = fields.Char('Calle', tracking=True)
    street2 = fields.Char('Calle 2', tracking=True)
    zip = fields.Char('Código Postal', change_default=True, tracking=True)
    city = fields.Char('Ciudad', tracking=True)
    
    state_id = fields.Many2one("res.country.state", string='Departamento' , required=True, domain="[('country_id', '=', country_id)]")
    country_id = fields.Many2one('res.country', string='País', required=True, default=lambda self: self.env.company.country_id.id)
    

    
    phone = fields.Char('Teléfono', required=True)
    mobile = fields.Char('Celular', required=True)
    email = fields.Char('Email')
    image = fields.Binary(string="Imagen")
    archive = fields.Binary(string="Archivo")
    name_archive = fields.Char("Nombre del archivo")
    
    price = fields.Monetary(string="Precio", required=True, default = 0, digits="Precio Dinámico", currency_field='moneda_id')
    moneda_id = fields.Many2one('res.currency', string='Moneda', default=lambda self: self.env.company.currency_id.id , required=True)
    igv = fields.Monetary(string="Igv", compute="_compute_price_igv", readonly="1", store=True, digits="Precio Dinámico", currency_field='moneda_id')
    total = fields.Monetary(string="Total",compute="_compute_price_total" ,readonly="1", store=True, digits="Precio Dinámico", currency_field='moneda_id')
    
    state = fields.Boolean(string="Estado", default=True)
    website = fields.Char(string="Sitio web")
    ratingHostel = fields.Selection([('1','1 Estrella'),('2','2 Estrellas'),('3','3 Estrellas'),('4','4 Estrellas'),('5','5 Estrellas')],string="Calificación", required=True, default="1")
    user_asign = fields.Many2one("res.users", string="Asignado", required=True,  default=lambda self: self.env.uid)
    
    reservations = fields.One2many('hostel.reservation','hostel_id',string="Reservas")
    
    reservation_count = fields.Integer(string='Nº Reservas', compute='_compute_reservation_count')

    
    ref_doc_id = fields.Reference(
    selection='_referencable_models',
    string='Documento de Referencia'
    )
    
    stateselection = fields.Selection([
        ('draft', 'No disponible'),
        ('available', 'Disponible'),
        ('closed', 'Cerrado')],
        'Estado', default="draft")
    
    def action_view_reservations(self):
        self.ensure_one()
        return {
            'name': 'Reservas del Hostal',
            'type': 'ir.actions.act_window',
            'res_model': 'hostel.reservation',
            'view_mode': 'list,form',
            'domain': [('hostel_id', '=', self.id)],
            'context': {'default_hostel_id': self.id},
        }
        
    def _compute_reservation_count(self):
        for hostel in self:
            hostel.reservation_count = len(hostel.reservations)
    
    
    @api.model
    def is_allowed_transition(self, old_state, new_state):
        allowed = [
            ('draft', 'available'),
            ('available', 'closed'),
            ('closed', 'draft')
        ]
        return (old_state, new_state) in allowed
    
    def change_state(self, new_state):
        for hostel in self:
            if hostel.is_allowed_transition(hostel.stateselection, new_state):
                hostel.stateselection = new_state
            else:
                msg = _('No se permite cambiar de %s a %s') % (hostel.stateselection, new_state)
                raise UserError(msg)
    
    def make_available(self):
        self.change_state('available')

    def make_closed(self):
        self.change_state('closed')


    #validacion nivel sql
    _sql_constraints = [("id_unique", "unique(hostel_code)", "¡El número de habitación debe ser único!")]

    @api.depends('hostel_code')
    def _compute_display_name(self):
        for record in self:
            name = record.name
            if record.hostel_code:
                name = f'{name} ({record.hostel_code})'
            record.display_name = name

    @api.depends("price")
    def _compute_price_igv(self):
        for record in self:
            record.igv = record.price * 0.18
            
            
    @api.depends("price", "igv")
    def _compute_price_total(self):
        for record in self:
            record.total = record.price + record.igv
            
            
            
    #validacion nivel python
    @api.onchange('price')
    def _onchange_price(self):
        if self.price < 0:
            return {
                'warning': {
                    'title': 'Advertencia',
                    'message': 'El precio no debe ser negativo.'
                }
            }

    @api.constrains('price')
    def _check_price_positive(self):
        for record in self:
            if record.price < 0:
                raise ValidationError("No se puede guardar un precio negativo.")

    @api.onchange('country_id')
    def _onchange_country_id(self):
        self.state_id = False




    @api.model
    def _referencable_models(self):
        models = self.env['ir.model'].search([
            ('field_id.name', '=', 'message_ids')
        ])
        return [(x.model, x.name) for x in models]
    
    def log_all_members(self):
        hostel_obj = self.env['hostel.reservation']

        # Crear una reserva ficticia
        new_reservation = hostel_obj.create({
            'name': 'Reserva automática',
            'partner_id': 1,  # Asegúrate de que exista un partner con este ID
            'hostel_id': self.id  # Si estás llamando desde hostel.room
        })

        print("Reserva Creada:", new_reservation)
        return True
    
    @api.model
    def _search_hostel(self):
        # Buscar todas las reservas (o en este caso, todos los hostales)
        all_hostel = self.search([])

        # Obtener solo los códigos de hostales
        codes = all_hostel.mapped('hostel_code')

        # (Opcional) Registrar en el log interno de Odoo
        _logger = self.env['ir.logging']
        _logger.create({
            'name': 'Códigos de Hostales',
            'type': 'server',
            'level': 'info',
            'message': f'Códigos encontrados: {codes}',
            'path': 'hostel',
            'func': '_search_hostel',
            'line': 1,
        })

        return codes
    
    def write(self, vals):
        res = super().write(vals)
        for record in self:
            if 'state' in vals:
                if record.state:
                    _logger.info("Hostal '%s' activado => estado 'available'", record.name)
                    record.stateselection = 'available'
                else:
                    _logger.info("Hostal '%s' desactivado => estado 'draft'", record.name)
                    record.stateselection = 'draft'
        return res

    @api.model
    def search_category_room(self):
        groups = self.env['hostel.room'].read_group(
            domain=[],
            fields=['room_category_id'],
            groupby=['room_category_id']
        )

        return {
                group['room_category_id'][1] : group['room_category_id_count'] 
                for group in groups if group.get('room_category_id')
            }
    
    @api.model
    def search_room_by_name(self, search_keyword):
        #self.flush() #Comentar si lo ejecuto atravez de odoorpc
        search_keyword = f"%{search_keyword}%"
        self.env.cr.execute(
            "SELECT id, name FROM hostel_reservation WHERE name ilike %s", 
            (search_keyword,)
        )
        return self.env.cr.dictfetchall()
    
    
    #TEST
    campo1 = fields.Float()
    campo2 = fields.Float()
    sumaCampo = fields.Float(compute="calcularCampo")
    
    @api.depends("campo1","campo2")
    def calcularCampo(self):
        for record in self:
            record.sumaCampo = record.campo1 + record.campo2
    
