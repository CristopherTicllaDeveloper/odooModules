{
    'name': 'PoS Customization',
    'summary': 'Personalizaciones para el módulo Punto de Venta',
    'description': 'Este módulo permite agregar archivos JS personalizados al Punto de Venta.',
    'author': 'Eliot Ticlla',
    'category': 'Point of Sale',
    'version': '1.0',
    'depends': ['point_of_sale'],
    'installable': True,
    'application': False,
    'assets':{
        'point_of_sale._assets_pos':[

            'point_of_sale_customization/static/src/overrides/point_of_sale_customization.js',
            'point_of_sale_customization/static/src/styles/point_of_sale_customization.scss',
            'point_of_sale_customization/static/src/templates/point_of_sale_customization.xml',
            
            'point_of_sale_customization/static/src/overrides/customButton.js',
            'point_of_sale_customization/static/src/templates/showButtoCustom.xml',            
            
            'point_of_sale_customization/static/src/overrides/showProducts.js',
            'point_of_sale_customization/static/src/components/popup_showProducts.js',
            'point_of_sale_customization/static/src/templates/showProducts.xml',
            'point_of_sale_customization/static/src/templates/popup_showProducts.xml'
        ]
    }
}
