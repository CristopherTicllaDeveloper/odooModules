from odoo.tests.common import TransactionCase, tagged

#En Odoo, aunque tú no escribas @tagged('standard'), todas las pruebas ya están implícitamente etiquetadas como standard por defecto.
@tagged('-at_install', 'post_install') #at_install: excluye esta prueba de la fase de instalación de módulos. #post_install: incluye esta prueba en la fase posterior a la instalación de todos los módulos.
class TestHostelRoomState(TransactionCase):

       def setUp(self, *args, **kwargs):
              super(TestHostelRoomState, self).setUp(*args, **kwargs)
                            
              self.member_ids = self.env['hostel.room.member'].create([
                     {
                     'name': 'Nikul Chaudhary',
                     'member_number': '007'
                     },
                     {
                     'name': 'Deepak Ahir',
                     'member_number': '357'
                     }
              ])

              # Crear habitación con los miembros
              self.test_hostel_room = self.env['hostel.room'].create({
              'name': 'Hostel Room 01',
              'room_no': '1',
              'member_ids': [(6, 0, self.member_ids.ids)]
              })

       def test_button_available(self):
              """Prueba: Botón make_available"""
              self.test_hostel_room.make_available()

              # Validar que Nikul está entre los miembros
              '''
              self.assertIn(
              self.member_ids,
              self.test_hostel_room.mapped('member_ids.partner_id')
              )
              '''

              # Validar que el estado es 'available'
              self.assertEqual(
              self.test_hostel_room.state,
              'available',
              'El estado de la habitación debe ser "available"'
              )
              

       def test_button_closed(self):
              """Prueba: Botón make_closed"""
              #self.test_hostel_room.make_available()
              self.test_hostel_room.make_closed()

              # Validar que el estado es 'closed'
              self.assertEqual(
              self.test_hostel_room.state,
              'occupied',
              'El estado de la habitación debe ser "closed"'
              )
