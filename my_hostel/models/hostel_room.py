import logging

from odoo import models,fields, api, exceptions,tools
from odoo.exceptions import UserError
_logger = logging.getLogger(__name__)

class HostelRoom(models.Model):
    _name = 'hostel.room'
    _description = "Descripcion de Habitaciones del Hotel"
    _inherit = ['mail.thread']

    name = fields.Char('Nombre', required=True, help="Nombre de la habitacion", tracking=True)
    remarks = fields.Text('Remarks',tracking=True)
    previous_room_id = fields.Many2one('hostel.room', string='Habitación anterior')
    room_no = fields.Char('Número de Habitación')
    floor_no = fields.Integer('Número de Piso')
    room_category_id = fields.Many2one('hostel.category', string='Categoría de Habitación')
    hostel_id = fields.Many2one('hostel.hostel', string='Hostal')
    student_ids = fields.One2many('hostel.student', 'room_id', string="Students")
    member_ids = fields.Many2many(
        comodel_name='hostel.room.member',
        string='Miembros'
    )

    # Aquí defines el campo `state`
    state = fields.Selection(
        [
            ('draft', 'Borrador'),
            ('available', 'Disponible'),
            ('occupied', 'Ocupada'),
        ],
        string='Estado',
        default='draft',
        tracking=True
    )

    # Método público que cambia el estado
    def make_available(self):
        for record in self:
            record.state = 'available'
        return True
    
    def make_closed(self):
        for record in self:
            record.state = 'occupied'
    
    @api.model
    def create(self, values):
        if not self.env.user.has_group('my_hostel.group_hostel_manager'):
            if values.get('remarks'):
                raise UserError(
                    'No tienes permiso para modificar el campo "remarks"'
                )
        return super(HostelRoom, self).create(values)
    
    def write(self, values):
        if not self.env.user.has_group('my_hostel.group_hostel_manager'):
            if values.get('remarks'):
                raise UserError(
                    'No tienes permiso para modificar el campo "remarks"'
                )
        return super(HostelRoom, self).write(values)


    @api.model
    def _name_search(self, name='', args=None, operator='ilike', limit=100, name_get_uid=None):
        args = [] if args is None else args.copy()
        if not (name == '' and operator == 'ilike'):
            args += ['|', '|',
                    ('name', operator, name),
                    ('isbn', operator, name),
                    ('author_ids.name', operator, name)
            ]
        return super(HostelRoom, self)._name_search(
            name=name, args=args, operator=operator,
            limit=limit, name_get_uid=name_get_uid
        )



    def action_remove_room_members(self):
        for student in self.student_ids:
            student.with_context(is_hostel_room=True).action_remove_room()

    @tools.ormcache('category_id')
    def action_category_with_amount(self):
        self.env.cr.execute("""
            SELECT
                hc.name,
                hc.amount
            FROM
                hostel_room AS hr
            JOIN
                hostel_category AS hc ON hc.id = hr.room_category_id
            WHERE
                hr.room_category_id = %(cate_id)s;
        """, {'cate_id': self.room_category_id.id})
        
        result = self.env.cr.fetchall()
        _logger.warning("Hostel Room With Amount: %s", result)



    
    @api.model
    def test_prefetching(self):
        # Obtener un conjunto de registros
        rooms = self.search([], limit=10)

        # Prefetching: accedemos a un campo (ej. name), se precargan todos
        for room in rooms:
            print("Room Name:", room.name)  # Esto activa el prefetch de todos los registros menos los que estan relacionados a otras tablas

        # Si después accedes a otro campo, se usa la caché
        for room in rooms:
            print("Room No:", room.room_no)  # Esto ya no hace otra consulta
            
            
class HostelRoomMember(models.Model):
    _name = 'hostel.room.member'
    _description = 'Hostel Room Member'

    name = fields.Char(string="Name")
    member_number = fields.Char(string="Member Number")
    room_id = fields.Many2one('hostel.room', string="Room")