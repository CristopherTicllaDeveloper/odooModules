from odoo import models, fields, api
from datetime import timedelta
from odoo.exceptions import ValidationError,UserError
from odoo.tools.translate import _

class HostelStudent(models.Model):
    _name = "hostel.student"
    _description = "Hostel Student Information"
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char("Student Name")
    gender = fields.Selection([
        ("male", "Male"),
        ("female", "Female"),
        ("other", "Other")
    ], string="Gender", help="Student gender")
    active = fields.Boolean("Active", default=True, help="Activate/Deactivate hostel record")
    hostel_id = fields.Many2one("hostel.hostel", "Hostel", help="Name of hostel")
    room_id = fields.Many2one("hostel.room", "Room", help="Select hostel room")
    status = fields.Selection([
        ("draft", "Draft"),
        ("reservation", "Reservation"),
        ("pending", "Pending"),
        ("paid", "Done"),
        ("discharge", "Discharge"),
        ("cancel", "Cancel")
    ], string="Status", copy=False, default="draft", help="State of the student hostel")
    admission_date = fields.Date("Admission Date", help="Date of admission in hostel", default=fields.Datetime.today)
    discharge_date = fields.Date("Discharge Date", help="Date on which student discharge")
    duration = fields.Integer("Duration", compute="_compute_check_duration", inverse="_inverse_duration", help="Enter duration of living")

    def action_remove_room(self):
            if self.env.context.get("is_hostel_room"):
                self.room_id = False


    @api.depends('admission_date', 'discharge_date')
    def _compute_check_duration(self):
        for record in self:
            if record.admission_date and record.discharge_date:
                record.duration = (record.discharge_date - record.admission_date).days
            else:
                record.duration = 0



    @api.depends('duration')
    def _inverse_duration(self):
        for record in self:
            if record.admission_date and record.duration:
                record.discharge_date = record.admission_date + timedelta(days=record.duration)



    def action_assign_room(self):
        self.ensure_one()
        if self.status != "paid":
            raise UserError(_("You can't assign a room if it's not paid."))

        room_as_superuser = self.env['hostel.room'].sudo()
        room_rec = room_as_superuser.create({
            "name": "Room A-103",
            "room_no": "A-103",
            "floor_no": 1,
            "room_category_id": self.env.ref("my_hostel.room_category_single").id,
            "hostel_id": self.hostel_id.id,
        })

    def action_assign_room2(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Assign Room',
            'res_model': 'assign.room.student.wizard',
            'view_mode': 'form',
            'view_id': self.env.ref('my_hostel.assign_room_student_wizard_form').id,
            'target': 'new',
            'context': {
                'default_room_id': self.room_id.id,
                'active_id': self.id
            }
        }

    def send_mail_assign_room(self):
        self.message_post_with_source('my_hostel.assign_room_to_student')
