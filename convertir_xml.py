#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para convertir XML de Microsoft Project a sintaxis YAML abreviada
Usa la nueva sintaxis: semanas es un objeto con claves numéricas
"""

import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
import re

def parse_duration(duration_str):
    """Convierte duración ISO 8601 (PT168H0M0S) a horas"""
    if not duration_str:
        return 0
    match = re.search(r'PT(\d+)H', duration_str)
    if match:
        return int(match.group(1))
    return 0

def calcular_holgura_desde_fechas(fecha_predecesora, fecha_actual):
    """Calcula la holgura basándose en la diferencia de fechas"""
    try:
        fecha_pred = datetime.fromisoformat(fecha_predecesora.replace('Z', '+00:00').split('T')[0])
        fecha_act = datetime.fromisoformat(fecha_actual.replace('Z', '+00:00').split('T')[0])
        diferencia = fecha_act - fecha_pred
        
        # Si la diferencia es negativa o cero, no hay holgura
        if diferencia.days <= 0:
            return None
        
        # Si es más de una semana, expresar en semanas
        if diferencia.days >= 7:
            semanas = diferencia.days // 7
            return f"{semanas}w"
        # Si es menos de una semana, expresar en días
        else:
            return f"{diferencia.days}d"
    except:
        return None

def calcular_semana(fecha_inicio_proyecto, fecha_tarea):
    """Calcula la semana relativa desde el inicio del proyecto"""
    try:
        inicio = datetime.fromisoformat(fecha_inicio_proyecto.replace('Z', '+00:00').split('T')[0])
        tarea = datetime.fromisoformat(fecha_tarea.replace('Z', '+00:00').split('T')[0])
        diferencia = tarea - inicio
        semanas = diferencia.days // 7
        return max(0, semanas)
    except:
        return 0

def mapear_etapa(nombre_etapa):
    """Mapea el nombre de la etapa a código YAML"""
    nombre_lower = nombre_etapa.lower()
    if 'establecimiento' in nombre_lower:
        return 'establecimiento'
    elif 'desarrollo' in nombre_lower:
        return 'desarrollo'
    elif 'fructificacion' in nombre_lower or 'fructificación' in nombre_lower:
        return 'fructificacion'
    elif 'propagacion' in nombre_lower or 'propagación' in nombre_lower:
        return 'propagacion'
    else:
        return 'establecimiento'  # Por defecto

def mapear_metodo(nombre_actividad):
    """Mapea el nombre de la actividad a un método"""
    nombre_lower = nombre_actividad.lower()
    if 'drench' in nombre_lower:
        return 'drench'
    elif 'solida' in nombre_lower or 'edafica' in nombre_lower or 'edáfica' in nombre_lower or 'star' in nombre_lower or 'nitromac' in nombre_lower or 'nitromag' in nombre_lower or 'complex' in nombre_lower or 'actyva' in nombre_lower:
        return 'edafica'
    elif 'foliar' in nombre_lower or 'cobre' in nombre_lower:
        return 'foliar'
    elif 'boleada' in nombre_lower or 'boleo' in nombre_lower:
        return 'manual'
    else:
        return 'manual'

def mapear_tratamientos(nombre_actividad):
    """Mapea el nombre de la actividad a tratamientos basado en patrones comunes"""
    tratamientos = []
    nombre_lower = nombre_actividad.lower()
    
    # Drench normalmente incluye nutrición, plagas y enfermedades
    if 'drench' in nombre_lower:
        tratamientos.extend(['nutricion', 'plagas', 'enfermedades'])
    
    # Solida/Star/Nitromac/Nitromag/Complex/Actyva son nutrición edáfica
    elif 'solida' in nombre_lower or 'star' in nombre_lower or 'nitromac' in nombre_lower or 'nitromag' in nombre_lower or 'complex' in nombre_lower or 'actyva' in nombre_lower:
        tratamientos.append('nutricion')
    
    # Foliar con cobre es para enfermedades
    elif 'foliar' in nombre_lower and 'cobre' in nombre_lower:
        tratamientos.extend(['enfermedades', 'nutricion'])
    
    # Foliar con calcio es nutrición
    elif 'foliar' in nombre_lower and 'calcio' in nombre_lower:
        tratamientos.append('nutricion')
        if 'cpa' in nombre_lower:
            tratamientos.append('forzamiento')
    
    # Foliar con D3 es nutrición
    elif 'foliar' in nombre_lower and ('d3' in nombre_lower or 'd 3' in nombre_lower):
        tratamientos.append('nutricion')
        if 'cpa' in nombre_lower:
            tratamientos.append('forzamiento')
    
    # Foliar con P3 es nutrición y resistencia
    elif 'foliar' in nombre_lower and ('p3' in nombre_lower or 'p 3' in nombre_lower):
        tratamientos.extend(['nutricion', 'resistencia'])
    
    # Foliar con hormona es hormonal
    elif 'foliar' in nombre_lower and 'hormona' in nombre_lower:
        tratamientos.extend(['hormonal', 'nutricion'])
    
    # Foliar cura es para enfermedades
    elif 'foliar' in nombre_lower and 'cura' in nombre_lower:
        tratamientos.extend(['enfermedades', 'nutricion'])
    
    # Forzamiento es forzamiento
    elif 'forzamiento' in nombre_lower:
        tratamientos.append('forzamiento')
    
    # Poda es estimulación
    elif 'poda' in nombre_lower:
        tratamientos.append('estimulacion')
    
    # Boleada es manual sin tratamientos
    elif 'boleada' in nombre_lower or 'boleo' in nombre_lower:
        pass  # Sin tratamientos
    
    # Cosecha es manual sin tratamientos
    elif 'cosecha' in nombre_lower:
        pass  # Sin tratamientos
    
    # Planteo no tiene tratamientos
    elif 'planteo' in nombre_lower:
        pass  # Sin tratamientos
    
    # Búsquedas específicas adicionales
    else:
        if 'nutricion' in nombre_lower or 'nutri' in nombre_lower:
            tratamientos.append('nutricion')
        if 'plagas' in nombre_lower or 'insecticida' in nombre_lower or 'nematicida' in nombre_lower:
            tratamientos.append('plagas')
        if 'enfermedades' in nombre_lower or 'fungicida' in nombre_lower or 'cobre' in nombre_lower or 'fitoftora' in nombre_lower or 'fusarium' in nombre_lower:
            tratamientos.append('enfermedades')
        if 'hormonal' in nombre_lower or 'hormona' in nombre_lower:
            tratamientos.append('hormonal')
        if 'estimulacion' in nombre_lower or 'estimulación' in nombre_lower:
            tratamientos.append('estimulacion')
        if 'forzamiento' in nombre_lower or 'cpa' in nombre_lower:
            tratamientos.append('forzamiento')
        if 'resistencia' in nombre_lower:
            tratamientos.append('resistencia')
        if 'malezas' in nombre_lower or 'herbicida' in nombre_lower:
            tratamientos.append('malezas')
    
    return tratamientos

def limpiar_nombre(nombre_actividad):
    """Limpia el nombre de la actividad removiendo números entre corchetes"""
    # Remover [01], [02], etc.
    nombre = re.sub(r'\[\d+\]', '', nombre_actividad)
    # Limpiar espacios múltiples
    nombre = ' '.join(nombre.split())
    return nombre.strip().upper()

def convertir_xml_a_yaml(archivo_xml, salida_yaml):
    """Convierte XML de MS Project a YAML con nueva sintaxis"""
    tree = ET.parse(archivo_xml)
    root = tree.getroot()
    
    # Namespace
    ns = {'ns': 'http://schemas.microsoft.com/project'}
    
    # Obtener fecha de inicio del proyecto
    start_date_elem = root.find('.//ns:StartDate', ns)
    fecha_inicio_proyecto = start_date_elem.text if start_date_elem is not None else '2026-06-14T00:00:00'
    
    # Buscar todas las tareas
    tareas = root.findall('.//ns:Task', ns)
    
    # Estructura para almacenar etapas y sus actividades
    etapas_dict = {}  # {etapa: {semana: [actividades]}}
    tareas_procesadas = {}  # {uid: actividad} para mapear dependencias
    
    # Primero identificar todas las etapas fenológicas (nivel 3, Summary=1)
    etapas_info = {}  # {uid_etapa: {'nombre': nombre, 'codigo': codigo}}
    etapa_actual_uid = None
    etapa_actual_codigo = None
    
    # Contador de códigos por etapa
    contador_codigos = {
        'establecimiento': 100,
        'desarrollo': 200,
        'fructificacion': 300,
        'propagacion': 400
    }
    
    for task in tareas:
        summary_elem = task.find('ns:Summary', ns)
        is_summary = summary_elem is not None and summary_elem.text == '1'
        
        outline_level_elem = task.find('ns:OutlineLevel', ns)
        outline_level = int(outline_level_elem.text) if outline_level_elem is not None else 0
        
        name_elem = task.find('ns:Name', ns)
        if name_elem is None:
            continue
        
        nombre = name_elem.text
        
        # Si es una etapa fenológica (nivel 3, Summary=1)
        if outline_level == 3 and is_summary:
            uid_elem = task.find('ns:UID', ns)
            uid = uid_elem.text if uid_elem is not None else None
            
            etapa_codigo = mapear_etapa(nombre)
            etapas_info[uid] = {
                'nombre': nombre,
                'codigo': etapa_codigo
            }
            etapa_actual_uid = uid
            etapa_actual_codigo = etapa_codigo
            
            # Inicializar estructura para esta etapa
            if etapa_codigo not in etapas_dict:
                etapas_dict[etapa_codigo] = {}
        
        # Si es una actividad (nivel 4, Summary=0) dentro de una etapa
        elif outline_level == 4 and not is_summary and etapa_actual_uid is not None:
            uid_elem = task.find('ns:UID', ns)
            uid = uid_elem.text if uid_elem is not None else None
            
            start_elem = task.find('ns:Start', ns)
            fecha_inicio = start_elem.text if start_elem is not None else fecha_inicio_proyecto
            
            # Calcular semana
            semana = calcular_semana(fecha_inicio_proyecto, fecha_inicio)
            semana_str = f"{semana:02d}"
            
            # Limpiar y procesar nombre
            nombre_limpio = limpiar_nombre(nombre)
            metodo = mapear_metodo(nombre)
            tratamientos = mapear_tratamientos(nombre)
            
            # Extraer dependencia del PredecessorLink si existe
            dependencia = None
            holgura = None
            predecessor_links = task.findall('ns:PredecessorLink', ns)
            if predecessor_links:
                # Tomar el primer predecesor (tipo 1 = Finish-to-Start)
                for pred_link in predecessor_links:
                    pred_uid_elem = pred_link.find('ns:PredecessorUID', ns)
                    if pred_uid_elem is not None:
                        pred_uid = pred_uid_elem.text
                        # Buscar la actividad predecesora para obtener su fecha
                        if pred_uid in tareas_procesadas:
                            dependencia = tareas_procesadas[pred_uid].get('cg')
                            # Buscar la tarea predecesora para obtener su fecha
                            for pred_task in tareas:
                                pred_uid_task = pred_task.find('ns:UID', ns)
                                if pred_uid_task is not None and pred_uid_task.text == pred_uid:
                                    pred_start_elem = pred_task.find('ns:Start', ns)
                                    if pred_start_elem is not None:
                                        fecha_predecesora = pred_start_elem.text
                                        # Calcular holgura basándose en la diferencia de fechas
                                        holgura = calcular_holgura_desde_fechas(fecha_predecesora, fecha_inicio)
                                    break
                            break
            
            # Generar código de actividad según la etapa
            codigo = contador_codigos[etapa_actual_codigo]
            contador_codigos[etapa_actual_codigo] += 1
            
            actividad = {
                'ac': nombre_limpio,
                'cg': codigo,
                'mt': metodo,
                'tt': tratamientos,
                'dp': dependencia,
                'hl': holgura,
                'pr': []  # Productos vacíos por ahora
            }
            
            # Agregar a la estructura de etapas
            if semana_str not in etapas_dict[etapa_actual_codigo]:
                etapas_dict[etapa_actual_codigo][semana_str] = []
            
            etapas_dict[etapa_actual_codigo][semana_str].append(actividad)
            
            # Guardar para mapear dependencias
            tareas_procesadas[uid] = actividad
    
    # Escribir YAML con nueva sintaxis simplificada
    with open(salida_yaml, 'w', encoding='utf-8') as f:
        f.write("# Programación de Actividades del Cultivo\n")
        f.write("# Convertido desde XML\n")
        f.write("# Estructura: eta (etapa) -> sem (objeto) -> array de actividades\n")
        f.write("# Sintaxis: eta=etapa, sem={semana: [actividades]}, act=actividad, cod=código, met=metodo, tra=tratamientos, dep=dependencia, hol=holgura, pro=productos\n")
        f.write("# Las repeticiones se calculan automáticamente\n\n")
        
        # Ordenar etapas según el orden esperado
        orden_etapas = ['establecimiento', 'desarrollo', 'fructificacion', 'propagacion']
        
        for etapa_codigo in orden_etapas:
            if etapa_codigo not in etapas_dict:
                continue
            
            f.write(f"- eta: {etapa_codigo}\n")
            f.write("  sem:\n")
            
            # Ordenar semanas numéricamente
            semanas_ordenadas = sorted(etapas_dict[etapa_codigo].keys(), key=lambda x: int(x))
            
            for semana_str in semanas_ordenadas:
                actividades_semana = etapas_dict[etapa_codigo][semana_str]
                f.write(f"    {semana_str}:\n")
                
                for actividad in actividades_semana:
                    f.write(f"      - act: {actividad['ac']}\n")
                    f.write(f"        cod: {actividad['cg']}\n")
                    f.write(f"        met: {actividad['mt']}\n")
                    
                    # Formatear tratamientos como lista YAML
                    if actividad['tt']:
                        tt_str = '[' + ', '.join(actividad['tt']) + ']'
                        f.write(f"        tra: {tt_str}\n")
                    else:
                        f.write(f"        tra: []\n")
                    
                    # Dependencia
                    if actividad['dp']:
                        f.write(f"        dep: {actividad['dp']}\n")
                    else:
                        f.write(f"        dep: null\n")
                    
                    # Holgura
                    if actividad['hl']:
                        f.write(f"        hol: {actividad['hl']}\n")
                    else:
                        f.write(f"        hol: null\n")
                    
                    # Productos
                    if actividad['pr']:
                        f.write(f"        pro:\n")
                        for producto in actividad['pr']:
                            f.write(f"          - \"{producto}\"\n")
                    else:
                        f.write(f"        pro: []\n")
                    
                    f.write("\n")
    
    total_actividades = sum(len(actividades) for semana_actividades in etapas_dict.values() for actividades in semana_actividades.values())
    print(f"✅ Conversión completada: {total_actividades} actividades convertidas")
    print(f"📄 Archivo guardado en: {salida_yaml}")
    print(f"📊 Etapas procesadas: {', '.join(etapas_dict.keys())}")
    return etapas_dict

if __name__ == '__main__':
    archivo_xml = '/Users/gamador/Downloads/Plantillas-1.xml'
    archivo_yaml = '/Users/gamador/Desktop/Diagrama de flujo actividades/plantilla_convertida.yaml'
    
    try:
        etapas = convertir_xml_a_yaml(archivo_xml, archivo_yaml)
        print(f"\n📊 Resumen por etapa:")
        for etapa, semanas in etapas.items():
            total = sum(len(actividades) for actividades in semanas.values())
            semanas_list = sorted(semanas.keys(), key=lambda x: int(x))
            print(f"   - {etapa}: {total} actividades en semanas {semanas_list[0]}-{semanas_list[-1]}")
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
