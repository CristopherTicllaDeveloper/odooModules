from odoo.tests.common import TransactionCase
from odoo.exceptions import ValidationError

class TestHostelPrice(TransactionCase):

    def test_igv_and_total(self):
        # Obtener país y estado válidos
        country = self.env.ref('base.pe', raise_if_not_found=False) or self.env['res.country'].search([], limit=1)
        state = self.env['res.country.state'].search([('country_id', '=', country.id)], limit=1)

        # Crear un hostal con price = 100.0
        hostel = self.env['hostel.hostel'].create({
            'name': 'Hostal de prueba 2',
            'hostel_code': 'HT001',
            'phone': '123456789',
            'mobile': '987654321',
            'email': 'prueba@hostal.com',
            'price': 100.0,
            'country_id': country.id,
            'state_id': state.id,
            'ratingHostel': '3',
            'user_asign': self.env.uid,
            'moneda_id': self.env.company.currency_id.id,
            'campo1': 10.0,
            'campo2': 10.0,
        })

        # Forzamos los cálculos por si no se han disparado automáticamente
        hostel._compute_price_igv()
        hostel._compute_price_total()
        hostel.calcularCampo()
        
        # Verificamos que el IGV es 18.0
        self.assertAlmostEqual(
            hostel.igv, 18.0, places=2,
            msg="El IGV no se calculó correctamente"
        )

        # Verificamos que el total es 118.0
        self.assertAlmostEqual(
            hostel.total, 118.0, places=2,
            msg="El Total no se calculó correctamente"
        )

        # Verificamos que se haga correctamente la suma
        self.assertAlmostEqual(
            hostel.sumaCampo, 20.0, places=2,
            msg="El Total no se calculó correctamente de sumaCampo"
        )
        

        with self.assertRaises(ValidationError):
            # Crear un hostal con price = -5 para probar que valida en negativo
            hosteltest = self.env['hostel.hostel'].create({
                'name': 'Hostal de prueba 2',
                'hostel_code': 'HT034',
                'phone': '123456789',
                'mobile': '987654321',
                'email': 'prueba@hostal.com',
                'price': -5,
                'country_id': country.id,
                'state_id': state.id,
                'ratingHostel': '3',
                'user_asign': self.env.uid,
                'moneda_id': self.env.company.currency_id.id,
                'campo1': 10.0,
                'campo2': 10.0,
            })