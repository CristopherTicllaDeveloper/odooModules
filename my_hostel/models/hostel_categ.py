from odoo import models, fields, api
from odoo.exceptions import ValidationError

class HostelCategory(models.Model):
    _name = "hostel.category"
    _description = "Categorias de Hoteles"
    _parent_store = True  # Habilita soporte para jerarquía
    _parent_name = "parent_id"

    name = fields.Char('Categoría')
    amount = fields.Float(string="Price")

    parent_id = fields.Many2one(
        'hostel.category',
        string='Categoría Padre',
        ondelete='restrict',
        index=True,
        domain="[('id', '!=', id)]"
    )

    parent_path = fields.Char(index=True)  # Necesario para _parent_store

    child_ids = fields.One2many(
        'hostel.category',
        'parent_id',
        string='Categorías Hijas'
    )

    @api.constrains('parent_id')
    def _check_hierarchy(self):
        if not self._check_recursion():
            raise ValidationError('¡Error! No puedes crear categorías recursivas.')
