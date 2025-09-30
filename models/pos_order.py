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
import pytz
from datetime import datetime
from odoo import api, models


class PosOrder(models.Model):
    """ Clase heredada del dashboard pos para agregar características del dashboard"""
    _inherit = 'pos.order'

    @api.model
    def get_department(self, option):
        """ Función para obtener los detalles de órdenes por compañía"""

        company_id = self.env.company.id
        if option == 'pos_hourly_sales':

            user_tz = self.env.user.tz if self.env.user.tz else pytz.UTC
            query = '''select  EXTRACT(hour FROM date_order at time zone 'utc' at time zone '{}') 
                       as date_month,sum(amount_total) from pos_order where  
                       EXTRACT(month FROM date_order::date) = EXTRACT(month FROM CURRENT_DATE) 
                       AND pos_order.company_id = ''' + str(
                company_id) + ''' group by date_month '''
            query = query.format(user_tz)
            label = 'HOURS'
        elif option == 'pos_monthly_sales':
            query = '''select  date_order::date as date_month,sum(amount_total) from pos_order where 
             EXTRACT(month FROM date_order::date) = EXTRACT(month FROM CURRENT_DATE) AND pos_order.company_id = ''' + str(
                company_id) + '''  group by date_month '''
            label = 'DAYS'
        else:
            query = '''select TO_CHAR(date_order,'MON')date_month,sum(amount_total) from pos_order where
             EXTRACT(year FROM date_order::date) = EXTRACT(year FROM CURRENT_DATE) AND pos_order.company_id = ''' + str(
                company_id) + ''' group by date_month'''
            label = 'MONTHS'
        self._cr.execute(query)
        docs = self._cr.dictfetchall()
        order = []
        for record in docs:
            order.append(record.get('sum'))
        today = []
        for record in docs:
            today.append(record.get('date_month'))
        final = [order, today, label]
        return final

    @api.model
    def get_details(self):
        """ Función para obtener los detalles de pago"""
        company_id = self.env.company.id
        cr = self._cr
        cr.execute(
            """select pos_payment_method.name ->>'en_US',sum(amount) from pos_payment inner join pos_payment_method on 
            pos_payment_method.id=pos_payment.payment_method_id group by pos_payment_method.name ORDER 
            BY sum(amount) DESC; """)
        payment_details = cr.fetchall()
        cr.execute(
            '''select hr_employee.name,sum(pos_order.amount_paid) as total,count(pos_order.amount_paid) as orders 
            from pos_order inner join hr_employee on pos_order.user_id = hr_employee.user_id 
            where pos_order.company_id =''' + str(
                company_id) + " " + '''GROUP BY hr_employee.name order by total DESC;''')
        salesperson = cr.fetchall()
        total_sales = []
        for rec in salesperson:
            rec = list(rec)
            sym_id = rec[1]
            company = self.env.company
            if company.currency_id.position == 'after':
                rec[1] = "%s %s" % (sym_id, company.currency_id.symbol)
            else:
                rec[1] = "%s %s" % (company.currency_id.symbol, sym_id)
            rec = tuple(rec)
            total_sales.append(rec)
        cr.execute(
            '''select DISTINCT(product_template.name) as product_name,sum(qty) as total_quantity from 
       pos_order_line inner join product_product on product_product.id=pos_order_line.product_id inner join 
       product_template on product_product.product_tmpl_id = product_template.id  where pos_order_line.company_id =''' + str(
                company_id) + ''' group by product_template.id ORDER 
       BY total_quantity DESC Limit 10 ''')
        selling_product = cr.fetchall()
        sessions = self.env['pos.config'].search([])
        sessions_list = []
        dict = {
            'opened': 'Opened',
            'opening_control': "Opening Control"
        }
        for session in sessions:
            st = dict.get(session.pos_session_state)
            if st == None:
                sessions_list.append({
                    'session': session.name,
                    'status': 'Closed'
                })
            else:
                sessions_list.append({
                    'session': session.name,
                    'status': dict.get(session.pos_session_state)
                })
        payments = []
        for rec in payment_details:
            rec = list(rec)
            sym_id = rec[1]
            company = self.env.company
            if company.currency_id.position == 'after':
                rec[1] = "%s %s" % (sym_id, company.currency_id.symbol)
            else:
                rec[1] = "%s %s" % (company.currency_id.symbol, sym_id)
            rec = tuple(rec)
            payments.append(rec)
        return {
            'payment_details': payments,
            'salesperson': total_sales,
            'selling_product': sessions_list,
        }

    @api.model
    def get_refund_details(self):
        """ Función para obtener los detalles de devoluciones"""
        default_date = datetime.today().date()
        pos_order = self.env['pos.order'].search([])
        total = 0
        today_refund_total = 0
        total_order_count = 0
        total_refund_count = 0
        today_sale = 0
        a = 0
        for rec in pos_order:
            if rec.amount_total < 0.0 and rec.date_order.date() == default_date:
                today_refund_total = today_refund_total + 1
            total_sales = rec.amount_total
            total = total + total_sales
            total_order_count = total_order_count + 1
            if rec.date_order.date() == default_date:
                today_sale = today_sale + 1
            if rec.amount_total < 0.0:
                total_refund_count = total_refund_count + 1
        magnitude = 0
        while abs(total) >= 1000:
            magnitude += 1
            total /= 1000.0
        # add more suffixes if you need them
        val = '%.2f%s' % (total, ['', 'K', 'M', 'G', 'T', 'P'][magnitude])
        pos_session = self.env['pos.session'].search([])
        total_session = 0
        for record in pos_session:
            total_session = total_session + 1
        return {
            'total_sale': val,
            'total_order_count': total_order_count,
            'total_refund_count': total_refund_count,
            'total_session': total_session,
            'today_refund_total': today_refund_total,
            'today_sale': today_sale,
        }

    @api.model
    def get_the_top_customer(self, ):
        """ Para obtener los detalles de los mejores clientes"""
        company_id = self.env.company.id
        query = '''select res_partner.name as customer,pos_order.partner_id,sum(pos_order.amount_paid) as amount_total from pos_order 
        inner join res_partner on res_partner.id = pos_order.partner_id where pos_order.company_id = ''' + str(
            company_id) + ''' GROUP BY pos_order.partner_id,
        res_partner.name  ORDER BY amount_total  DESC LIMIT 10;'''
        self._cr.execute(query)
        docs = self._cr.dictfetchall()

        order = []
        for record in docs:
            order.append(record.get('amount_total'))
        day = []
        for record in docs:
            day.append(record.get('customer'))
        final = [order, day]
        return final

    @api.model
    def get_the_top_products(self):
        """ Función para obtener los productos más vendidos"""
        company_id = self.env.company.id
        query = '''select DISTINCT(product_template.name)->>'en_US' as product_name,sum(qty) as total_quantity from 
       pos_order_line inner join product_product on product_product.id=pos_order_line.product_id inner join 
       product_template on product_product.product_tmpl_id = product_template.id where pos_order_line.company_id = ''' + str(
            company_id) + ''' group by product_template.id ORDER 
       BY total_quantity DESC Limit 10 '''
        self._cr.execute(query)
        top_product = self._cr.dictfetchall()
        total_quantity = []
        for record in top_product:
            total_quantity.append(record.get('total_quantity'))
        product_name = []
        for record in top_product:
            product_name.append(record.get('product_name'))
        final = [total_quantity, product_name]
        return final

    @api.model
    def get_the_top_categories(self):
        """ Función para obtener las categorías de productos más vendidas"""
        company_id = self.env.company.id
        query = '''select DISTINCT(product_category.complete_name) as product_category,sum(qty) as total_quantity 
        from pos_order_line inner join product_product on product_product.id=pos_order_line.product_id  inner join 
        product_template on product_product.product_tmpl_id = product_template.id inner join product_category on 
        product_category.id =product_template.categ_id where pos_order_line.company_id = ''' + str(
            company_id) + ''' group by product_category ORDER BY total_quantity DESC '''
        self._cr.execute(query)
        top_product = self._cr.dictfetchall()
        total_quantity = []
        for record in top_product:
            total_quantity.append(record.get('total_quantity'))
        product_categ = []
        for record in top_product:
            product_categ.append(record.get('product_category'))
        final = [total_quantity, product_categ]
        return final

    # ========================================================================
    # REPORTES MEJORADOS POR ADDERLY MARTE (RENACE.TECH)
    # ========================================================================

    @api.model
    def get_profit_analysis(self, period='month'):
        """
        Análisis avanzado de ganancias por período
        Args:
            period: 'day', 'week', 'month', 'year'
        Returns:
            dict: Datos de ganancias, costos y márgenes
        """
        company_id = self.env.company.id
        
        # Configurar filtros de fecha según el período
        date_filters = {
            'day': "DATE(date_order) = CURRENT_DATE",
            'week': "date_order >= CURRENT_DATE - INTERVAL '7 days'",
            'month': "EXTRACT(month FROM date_order) = EXTRACT(month FROM CURRENT_DATE) AND EXTRACT(year FROM date_order) = EXTRACT(year FROM CURRENT_DATE)",
            'year': "EXTRACT(year FROM date_order) = EXTRACT(year FROM CURRENT_DATE)"
        }
        
        date_filter = date_filters.get(period, date_filters['month'])
        
        query = f'''
            SELECT 
                DATE(po.date_order) as fecha,
                SUM(po.amount_total) as ventas_totales,
                SUM(pol.qty * pp.standard_price) as costo_total,
                SUM(po.amount_total) - SUM(pol.qty * pp.standard_price) as ganancia_bruta,
                CASE 
                    WHEN SUM(po.amount_total) > 0 
                    THEN ((SUM(po.amount_total) - SUM(pol.qty * pp.standard_price)) / SUM(po.amount_total)) * 100
                    ELSE 0 
                END as margen_porcentaje
            FROM pos_order po
            INNER JOIN pos_order_line pol ON po.id = pol.order_id
            INNER JOIN product_product pp ON pol.product_id = pp.id
            WHERE po.company_id = {company_id} 
                AND {date_filter}
                AND po.state IN ('paid', 'done', 'invoiced')
            GROUP BY DATE(po.date_order)
            ORDER BY fecha DESC
            LIMIT 30
        '''
        
        self._cr.execute(query)
        results = self._cr.dictfetchall()
        
        # Formatear resultados
        fechas = []
        ventas = []
        costos = []
        ganancias = []
        margenes = []
        
        for record in results:
            fechas.append(record['fecha'].strftime('%Y-%m-%d') if record['fecha'] else '')
            ventas.append(float(record['ventas_totales'] or 0))
            costos.append(float(record['costo_total'] or 0))
            ganancias.append(float(record['ganancia_bruta'] or 0))
            margenes.append(float(record['margen_porcentaje'] or 0))
        
        return {
            'fechas': fechas,
            'ventas_totales': ventas,
            'costos_totales': costos,
            'ganancias_brutas': ganancias,
            'margenes_porcentaje': margenes,
            'periodo': period
        }

    @api.model
    def get_best_selling_products_advanced(self, limit=10, period='month'):
        """
        Reporte avanzado de productos más vendidos con análisis de ganancias
        Args:
            limit: Número de productos a mostrar
            period: 'day', 'week', 'month', 'year'
        Returns:
            dict: Productos con ventas, ganancias y análisis
        """
        company_id = self.env.company.id
        
        date_filters = {
            'day': "DATE(po.date_order) = CURRENT_DATE",
            'week': "po.date_order >= CURRENT_DATE - INTERVAL '7 days'",
            'month': "EXTRACT(month FROM po.date_order) = EXTRACT(month FROM CURRENT_DATE) AND EXTRACT(year FROM po.date_order) = EXTRACT(year FROM CURRENT_DATE)",
            'year': "EXTRACT(year FROM po.date_order) = EXTRACT(year FROM CURRENT_DATE)"
        }
        
        date_filter = date_filters.get(period, date_filters['month'])
        
        query = f'''
            SELECT 
                pt.name->>'en_US' as producto,
                SUM(pol.qty) as cantidad_vendida,
                SUM(pol.price_subtotal) as ingresos_totales,
                SUM(pol.qty * pp.standard_price) as costo_total,
                SUM(pol.price_subtotal) - SUM(pol.qty * pp.standard_price) as ganancia_bruta,
                CASE 
                    WHEN SUM(pol.price_subtotal) > 0 
                    THEN ((SUM(pol.price_subtotal) - SUM(pol.qty * pp.standard_price)) / SUM(pol.price_subtotal)) * 100
                    ELSE 0 
                END as margen_porcentaje,
                AVG(pol.price_unit) as precio_promedio,
                COUNT(DISTINCT po.id) as num_ordenes
            FROM pos_order_line pol
            INNER JOIN pos_order po ON pol.order_id = po.id
            INNER JOIN product_product pp ON pol.product_id = pp.id
            INNER JOIN product_template pt ON pp.product_tmpl_id = pt.id
            WHERE po.company_id = {company_id}
                AND {date_filter}
                AND po.state IN ('paid', 'done', 'invoiced')
            GROUP BY pt.id, pt.name
            ORDER BY cantidad_vendida DESC, ganancia_bruta DESC
            LIMIT {limit}
        '''
        
        self._cr.execute(query)
        results = self._cr.dictfetchall()
        
        productos = []
        cantidades = []
        ingresos = []
        ganancias = []
        margenes = []
        precios_promedio = []
        num_ordenes = []
        
        for record in results:
            productos.append(record['producto'] or 'Sin nombre')
            cantidades.append(float(record['cantidad_vendida'] or 0))
            ingresos.append(float(record['ingresos_totales'] or 0))
            ganancias.append(float(record['ganancia_bruta'] or 0))
            margenes.append(float(record['margen_porcentaje'] or 0))
            precios_promedio.append(float(record['precio_promedio'] or 0))
            num_ordenes.append(int(record['num_ordenes'] or 0))
        
        return {
            'productos': productos,
            'cantidades_vendidas': cantidades,
            'ingresos_totales': ingresos,
            'ganancias_brutas': ganancias,
            'margenes_porcentaje': margenes,
            'precios_promedio': precios_promedio,
            'numero_ordenes': num_ordenes,
            'periodo': period,
            'limite': limit
        }

    @api.model
    def get_sales_performance_kpis(self):
        """
        KPIs de rendimiento de ventas
        Returns:
            dict: Indicadores clave de rendimiento
        """
        company_id = self.env.company.id
        
        # KPIs del día actual
        query_today = f'''
            SELECT 
                COUNT(*) as ordenes_hoy,
                SUM(amount_total) as ventas_hoy,
                AVG(amount_total) as ticket_promedio_hoy,
                SUM(CASE WHEN amount_total < 0 THEN 1 ELSE 0 END) as devoluciones_hoy
            FROM pos_order 
            WHERE company_id = {company_id}
                AND DATE(date_order) = CURRENT_DATE
                AND state IN ('paid', 'done', 'invoiced')
        '''
        
        # KPIs del mes actual
        query_month = f'''
            SELECT 
                COUNT(*) as ordenes_mes,
                SUM(amount_total) as ventas_mes,
                AVG(amount_total) as ticket_promedio_mes,
                SUM(CASE WHEN amount_total < 0 THEN 1 ELSE 0 END) as devoluciones_mes
            FROM pos_order 
            WHERE company_id = {company_id}
                AND EXTRACT(month FROM date_order) = EXTRACT(month FROM CURRENT_DATE)
                AND EXTRACT(year FROM date_order) = EXTRACT(year FROM CURRENT_DATE)
                AND state IN ('paid', 'done', 'invoiced')
        '''
        
        # Comparación con mes anterior
        query_prev_month = f'''
            SELECT 
                COUNT(*) as ordenes_mes_anterior,
                SUM(amount_total) as ventas_mes_anterior
            FROM pos_order 
            WHERE company_id = {company_id}
                AND EXTRACT(month FROM date_order) = EXTRACT(month FROM CURRENT_DATE - INTERVAL '1 month')
                AND EXTRACT(year FROM date_order) = EXTRACT(year FROM CURRENT_DATE - INTERVAL '1 month')
                AND state IN ('paid', 'done', 'invoiced')
        '''
        
        self._cr.execute(query_today)
        kpis_today = self._cr.dictfetchone() or {}
        
        self._cr.execute(query_month)
        kpis_month = self._cr.dictfetchone() or {}
        
        self._cr.execute(query_prev_month)
        kpis_prev_month = self._cr.dictfetchone() or {}
        
        # Calcular crecimiento
        ventas_mes = float(kpis_month.get('ventas_mes', 0))
        ventas_mes_anterior = float(kpis_prev_month.get('ventas_mes_anterior', 0))
        
        crecimiento_ventas = 0
        if ventas_mes_anterior > 0:
            crecimiento_ventas = ((ventas_mes - ventas_mes_anterior) / ventas_mes_anterior) * 100
        
        return {
            'ordenes_hoy': int(kpis_today.get('ordenes_hoy', 0)),
            'ventas_hoy': float(kpis_today.get('ventas_hoy', 0)),
            'ticket_promedio_hoy': float(kpis_today.get('ticket_promedio_hoy', 0)),
            'devoluciones_hoy': int(kpis_today.get('devoluciones_hoy', 0)),
            'ordenes_mes': int(kpis_month.get('ordenes_mes', 0)),
            'ventas_mes': ventas_mes,
            'ticket_promedio_mes': float(kpis_month.get('ticket_promedio_mes', 0)),
            'devoluciones_mes': int(kpis_month.get('devoluciones_mes', 0)),
            'crecimiento_ventas_porcentaje': round(crecimiento_ventas, 2),
            'ventas_mes_anterior': ventas_mes_anterior
        }

    @api.model
    def get_hourly_sales_analysis(self, date_filter='today'):
        """
        Análisis de ventas por horas para identificar picos de venta
        Args:
            date_filter: 'today', 'yesterday', 'week'
        Returns:
            dict: Ventas por hora con análisis
        """
        company_id = self.env.company.id
        user_tz = self.env.user.tz if self.env.user.tz else 'UTC'
        
        date_conditions = {
            'today': "DATE(date_order) = CURRENT_DATE",
            'yesterday': "DATE(date_order) = CURRENT_DATE - INTERVAL '1 day'",
            'week': "date_order >= CURRENT_DATE - INTERVAL '7 days'"
        }
        
        date_condition = date_conditions.get(date_filter, date_conditions['today'])
        
        query = f'''
            SELECT 
                EXTRACT(hour FROM date_order AT TIME ZONE 'UTC' AT TIME ZONE '{user_tz}') as hora,
                COUNT(*) as num_ordenes,
                SUM(amount_total) as ventas_totales,
                AVG(amount_total) as ticket_promedio
            FROM pos_order 
            WHERE company_id = {company_id}
                AND {date_condition}
                AND state IN ('paid', 'done', 'invoiced')
            GROUP BY hora
            ORDER BY hora
        '''
        
        self._cr.execute(query)
        results = self._cr.dictfetchall()
        
        horas = []
        ordenes = []
        ventas = []
        tickets_promedio = []
        
        # Crear array completo de 24 horas
        for hour in range(24):
            horas.append(f"{hour:02d}:00")
            
            # Buscar datos para esta hora
            hour_data = next((r for r in results if int(r['hora']) == hour), None)
            
            if hour_data:
                ordenes.append(int(hour_data['num_ordenes']))
                ventas.append(float(hour_data['ventas_totales']))
                tickets_promedio.append(float(hour_data['ticket_promedio']))
            else:
                ordenes.append(0)
                ventas.append(0.0)
                tickets_promedio.append(0.0)
        
        # Identificar hora pico
        max_ventas_idx = ventas.index(max(ventas)) if ventas else 0
        hora_pico = horas[max_ventas_idx] if ventas else "00:00"
        
        return {
            'horas': horas,
            'num_ordenes': ordenes,
            'ventas_totales': ventas,
            'tickets_promedio': tickets_promedio,
            'hora_pico': hora_pico,
            'ventas_hora_pico': max(ventas) if ventas else 0,
            'filtro_fecha': date_filter
        }
