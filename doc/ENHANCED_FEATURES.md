# Enhanced POS Dashboard Features

## Desarrollado por Adderly Marte (renace.tech)

Este documento describe las funcionalidades avanzadas agregadas al módulo POS Dashboard de Odoo 18.0.

## Nuevos Métodos de Análisis

### 1. Análisis Avanzado de Ganancias (`get_profit_analysis`)

**Propósito:** Proporciona un análisis detallado de ganancias, costos y márgenes de beneficio por período.

**Parámetros:**
- `period` (string): 'day', 'week', 'month', 'year'

**Retorna:**
```python
{
    'fechas': ['2024-09-30', '2024-09-29', ...],
    'ventas_totales': [1500.00, 1200.00, ...],
    'costos_totales': [900.00, 720.00, ...],
    'ganancias_brutas': [600.00, 480.00, ...],
    'margenes_porcentaje': [40.00, 40.00, ...],
    'periodo': 'month'
}
```

**Uso desde JavaScript:**
```javascript
this._rpc({
    model: 'pos.order',
    method: 'get_profit_analysis',
    args: ['month']
}).then(function (result) {
    // Procesar datos de ganancias
    console.log('Ganancias:', result.ganancias_brutas);
});
```

### 2. Productos Más Vendidos Avanzado (`get_best_selling_products_advanced`)

**Propósito:** Análisis completo de productos más vendidos incluyendo ganancias y métricas de rendimiento.

**Parámetros:**
- `limit` (int): Número de productos a mostrar (default: 10)
- `period` (string): 'day', 'week', 'month', 'year'

**Retorna:**
```python
{
    'productos': ['Producto A', 'Producto B', ...],
    'cantidades_vendidas': [150, 120, ...],
    'ingresos_totales': [3000.00, 2400.00, ...],
    'ganancias_brutas': [1200.00, 960.00, ...],
    'margenes_porcentaje': [40.00, 40.00, ...],
    'precios_promedio': [20.00, 20.00, ...],
    'numero_ordenes': [75, 60, ...],
    'periodo': 'month',
    'limite': 10
}
```

### 3. KPIs de Rendimiento de Ventas (`get_sales_performance_kpis`)

**Propósito:** Indicadores clave de rendimiento con comparaciones de crecimiento.

**Parámetros:** Ninguno

**Retorna:**
```python
{
    'ordenes_hoy': 25,
    'ventas_hoy': 1500.00,
    'ticket_promedio_hoy': 60.00,
    'devoluciones_hoy': 2,
    'ordenes_mes': 750,
    'ventas_mes': 45000.00,
    'ticket_promedio_mes': 60.00,
    'devoluciones_mes': 15,
    'crecimiento_ventas_porcentaje': 12.5,
    'ventas_mes_anterior': 40000.00
}
```

### 4. Análisis de Ventas por Horas (`get_hourly_sales_analysis`)

**Propósito:** Identifica patrones de venta por horas y picos de actividad.

**Parámetros:**
- `date_filter` (string): 'today', 'yesterday', 'week'

**Retorna:**
```python
{
    'horas': ['00:00', '01:00', ..., '23:00'],
    'num_ordenes': [0, 0, 5, 15, ...],
    'ventas_totales': [0.0, 0.0, 300.0, 900.0, ...],
    'tickets_promedio': [0.0, 0.0, 60.0, 60.0, ...],
    'hora_pico': '14:00',
    'ventas_hora_pico': 1200.00,
    'filtro_fecha': 'today'
}
```

## Características Técnicas

### Herencia del Modelo
Todos los nuevos métodos extienden el modelo `pos.order` usando herencia de Odoo:

```python
class PosOrder(models.Model):
    _inherit = 'pos.order'
    
    @api.model
    def get_profit_analysis(self, period='month'):
        # Implementación del método
```

### Consultas SQL Optimizadas
Los métodos utilizan consultas SQL directas para mejor rendimiento:

- Filtros por compañía para multi-tenancy
- Joins optimizados entre tablas relacionadas
- Agregaciones eficientes para grandes volúmenes de datos
- Manejo de zonas horarias del usuario

### Seguridad y Validación
- Validación de parámetros de entrada
- Filtros de seguridad por compañía
- Manejo de errores y valores nulos
- Estados de órdenes válidos ('paid', 'done', 'invoiced')

## Integración con Frontend

### Ejemplo de Uso en JavaScript
```javascript
// Obtener análisis de ganancias mensual
var self = this;
this._rpc({
    model: 'pos.order',
    method: 'get_profit_analysis',
    args: ['month']
}).then(function (data) {
    self.render_profit_chart(data);
});

// Obtener productos más vendidos de la semana
this._rpc({
    model: 'pos.order',
    method: 'get_best_selling_products_advanced',
    args: [5, 'week']  // Top 5 productos de la semana
}).then(function (data) {
    self.update_products_table(data);
});
```

### Visualización con Chart.js
Los datos están formateados para uso directo con Chart.js:

```javascript
// Gráfico de ganancias
var ctx = document.getElementById('profitChart').getContext('2d');
var profitChart = new Chart(ctx, {
    type: 'line',
    data: {
        labels: data.fechas,
        datasets: [{
            label: 'Ganancias Brutas',
            data: data.ganancias_brutas,
            borderColor: 'rgb(75, 192, 192)',
            tension: 0.1
        }]
    }
});
```

## Casos de Uso

### 1. Dashboard Ejecutivo
- KPIs diarios y mensuales
- Comparaciones de crecimiento
- Análisis de tendencias

### 2. Análisis de Productos
- Identificar productos más rentables
- Optimizar inventario basado en rotación
- Análisis de márgenes por producto

### 3. Optimización Operacional
- Identificar horas pico para staffing
- Análisis de patrones de venta
- Planificación de recursos

### 4. Reportes Financieros
- Análisis de rentabilidad por período
- Seguimiento de costos y márgenes
- Proyecciones basadas en tendencias

## Mantenimiento y Soporte

**Desarrollador:** Adderly Marte  
**Empresa:** renace.tech  
**Versión:** 18.0.1.0.1  
**Compatibilidad:** Odoo 18.0+  

Para soporte técnico o mejoras adicionales, contactar al desarrollador.
