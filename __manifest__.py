{
    'name': 'MES - Üretim Yönetim Sistemi',
    'version': '16.0.1.0.0',
    'category': 'Manufacturing',
    'summary': 'Manufacturing Execution System - Üretim Takip Sistemi',
    'description': """
        MES Modülü:
        - Ana Veriler (Ürünler)
        - Kalıp Yönetimi
        - Kalite Parametreleri (Arıza, Duruş, Uygunsuzluk Tanımları)
        - Operasyon (Operatör Emirleri)
    """,
    'author': 'iQM',
    'depends': ['base', 'product', 'uom'],
    'data': [
        'security/ir.model.access.csv',
        'data/mes_sequence.xml',
        'views/mes_product_views.xml',
        'views/mes_mold_views.xml',
        'views/mes_fault_definition_views.xml',
        'views/mes_downtime_definition_views.xml',
        'views/mes_nonconformity_definition_views.xml',
        'views/mes_operator_order_views.xml',
        'views/mes_menus.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
    'test_tags': 'mes',
}
