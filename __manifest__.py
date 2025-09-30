# -*- coding: utf-8 -*-
################################################################################
#
#    Cybrosys Technologies Pvt. Ltd.
#    Copyright (C) 2024-TODAY Cybrosys Technologies(<https://www.cybrosys.com>).
#    Author: Bhagyadev KP (odoo@cybrosys.com)
#    Enhanced by: Adderly Marte (renace.tech) - Advanced Reports & Analytics
#
#    This program is free software: you can modify
#    it under the terms of the GNU Affero General Public License (AGPL) as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <https://www.gnu.org/licenses/>.
#
################################################################################
{
    'name': "Dashboard POS",
    'version': '18.0.1.0.1',
    'category': 'Punto de Venta',
    'summary': """Dashboard POS Avanzado con Análisis y Reportes Mejorados""",
    'description': """Dashboard POS mejorado con análisis avanzados, reportes de ganancias, análisis de productos más vendidos y funciones completas de inteligencia de negocios""",
    'author': 'Cybrosys Techno Solutions, Adderly Marte (renace.tech)',
    'company': 'Cybrosys Techno Solutions',
    'maintainer': 'Adderly Marte (renace.tech)',
    'contributors': ['Bhagyadev KP', 'Adderly Marte'],
    'website': "https://www.cybrosys.com",
    'depends': ['hr', 'point_of_sale', 'web'],
    'data': [
        'views/pos_order_views.xml'
    ],
    'assets': {
        'web.assets_backend': [
            'dashboard_pos/static/src/xml/pos_dashboard.xml',
            'dashboard_pos/static/src/js/pos_dashboard.js',
            'dashboard_pos/static/src/css/pos_dashboard.css',
            'https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.0/chart.umd.min.js',
            'https://cdnjs.cloudflare.com/ajax/libs/jquery/3.7.1/jquery.min.js'
        ],
    },
    'external_dependencies': {
        'python': ['pandas'],
    },
    'images': ['static/description/banner.png'],
    'license': "AGPL-3",
    'installable': True,
    'application': False,
}
