# Programación de Actividades del Cultivo

Sistema completo para gestionar la programación y flujo de actividades del cultivo con sintaxis YAML editable por código/IA.

## 🚀 Inicio Rápido

1. **Abre el archivo** `cultivo_pina_app.html` en cualquier navegador moderno
2. **Edita el YAML** en el panel izquierdo
3. **Visualiza el diagrama** en tiempo real en el panel derecho
4. **Exporta a PDF** con el botón "Exportar PDF"

## 📁 Archivos del Sistema

- **`cultivo_pina_app.html`** - Aplicación principal (standalone, todo en un archivo)
- **`cultivo_pina_establecimiento.yaml`** - Ejemplo de datos YAML para la etapa de Establecimiento
- **`README.md`** - Este archivo

## 📝 Sintaxis YAML

### Estructura Jerárquica

La estructura YAML es jerárquica para evitar repetición de datos:
- **Etapa (et)** agrupa todas las actividades de esa etapa
- **Semana (wk)** agrupa actividades que ocurren en la misma semana
- **Actividades** se anidan dentro de cada semana

### Estructura Básica

```yaml
- et: establecimiento | desarrollo | fructificacion | propagacion
  semanas:
    - wk: 01
      actividades:
        - ac: NOMBRE DE LA ACTIVIDAD
          cg: 101
          mt: drench | edafica | foliar | manual
          tt: [nutricion, plagas, enfermedades, hormonal, estimulacion, forzamiento, resistencia, malezas]
          dp: 100
          hl: 1w
          ob: |
            Texto multilínea
            con observaciones
```

**Abreviaciones:**
- `et`: Etapa (encabezado que agrupa semanas)
- `wk`: Semana (siempre dos dígitos: 01, 02, ..., 52) - encabezado que agrupa actividades
- `ac`: Actividad
- `cg`: Código de actividad (para referencias y dependencias)
- `mt`: Método
- `tt`: Tratamientos
- `dp`: Dependencia (código de actividad de la que depende)
- `hl`: Holgura (rigidez de la dependencia: `1w` = 1 semana, `1d` = 1 día, `null` = sin holgura)
- `ob`: Observaciones

**Nota sobre Repeticiones:**
Las repeticiones se calculan automáticamente. Actividades con el mismo nombre (sin números finales) en la misma etapa se numeran secuencialmente (1, 2, 3...). El contador de repeticiones se resetea al cambiar de etapa.

### Ejemplo Completo

```yaml
- et: establecimiento
  semanas:
    - wk: 03
      actividades:
        - ac: DRENCH 1
          cg: 101
          mt: drench
          tt: [nutricion, plagas, enfermedades]
          dp: 100
          hl: 3w
          ob: |
            2,600 L/ha
            Insecticida para plagas de suelo
            Nematicida, Acaricida
            Fungicida para Fusarium
```

### Nota sobre Numeración de Semanas

Las semanas deben usar **siempre dos dígitos** para garantizar el ordenamiento correcto:
- ✅ Correcto: `wk: 01`, `wk: 02`, `wk: 09`, `wk: 10`, `wk: 52`
- ❌ Incorrecto: `wk: 1`, `wk: 2`, `wk: 9` (causan problemas de ordenamiento)

### Múltiples Actividades en la Misma Semana

Si hay múltiples actividades en la misma semana, simplemente agrégalas dentro del mismo `wk`:

```yaml
- et: establecimiento
  semanas:
    - wk: 09
      actividades:
        - ac: PODA
          cg: 103
          mt: manual
          tt: [estimulacion]
          dp: 100
          hl: 9w
          ob: ""
        
        - ac: DRENCH 2
          cg: 104
          mt: drench
          tt: [nutricion, plagas, enfermedades]
          dp: 101
          hl: 6w
          ob: Mismos tratamientos que Drench 1
```

Ambas actividades aparecerán en la misma fila de la semana correspondiente.

### Dependencias y Holgura

- **`dp` (Dependencia)**: Código de la actividad (`cg`) de la que depende esta actividad
- **`hl` (Holgura)**: Tiempo de espera después de la dependencia:
  - `1w` = 1 semana después
  - `1d` = 1 día después
  - `null` = sin holgura (dependencia inmediata)

### Tratamientos Disponibles

- `nutricion` - Nutrición foliar o edáfica
- `plagas` - Control de plagas
- `enfermedades` - Control de enfermedades
- `hormonal` - Tratamiento hormonal
- `estimulacion` - Estimulación
- `forzamiento` - Forzamiento (CPA)
- `resistencia` - Resistencia
- `malezas` - Control de malezas

### Métodos de Aplicación

- `drench` - Aplicación con alta cantidad de agua (azul)
- `edafica` - Aplicación sólida al suelo (amarillo)
- `foliar` - Aplicación por aspersión (verde)
- `manual` - Actividades manuales (morado)

## 💾 Persistencia de Datos

### LocalStorage Automático
- Los datos se guardan automáticamente en el navegador
- Se cargan automáticamente al abrir la aplicación
- **No se pierden** al cerrar el navegador

### Exportar/Importar YAML
- **Exportar**: Botón "📥 Exportar YAML" - Descarga el YAML actual
- **Importar**: Botón "📤 Importar YAML" - Carga un archivo YAML

### Versionamiento con Git
- Guarda los archivos `.yaml` en un repositorio Git
- Historial completo de cambios
- Fácil compartir entre usuarios

## 🎨 Visualización

### Estructura de la Tabla
- **Filas**: Números de semana (ordenadas automáticamente)
- **Columnas**: Etapas fenológicas (Establecimiento, Desarrollo, Fructificación, Propagación)
- **Colores por etapa**: Cada columna tiene un color de fondo distintivo
- **Colores por método**: Cada actividad tiene color según su método de aplicación

### Características Visuales
- Badges de tratamientos con colores distintivos
- Número de repetición `[Rep: N]` visible
- Observaciones debajo de cada actividad
- Hover effects para mejor UX

## 📤 Exportación a PDF

1. Click en "🖨️ Exportar PDF"
2. O usa `Ctrl+P` / `Cmd+P`
3. El editor YAML se oculta automáticamente
4. Solo se imprime la tabla visual
5. Guarda como PDF desde el diálogo de impresión

## 🔧 Edición con IA

### Para la IA:
1. Exporta el YAML actual
2. Pide a la IA que modifique el YAML según tus necesidades
3. Importa el YAML modificado
4. El diagrama se actualiza automáticamente

### Ejemplo de prompt para IA:
```
"Agrega una nueva actividad en la semana 15 de la etapa de desarrollo:
- et: desarrollo
  semanas:
    - wk: 15
      actividades:
        - ac: FOLIAR 1
          cg: 201
          mt: foliar
          tt: [nutricion, estimulacion]
          dp: 107
          hl: 1w
          ob: Inicio de desarrollo vegetativo"
```

## 📊 Etapas Fenológicas

1. **🌱 ESTABLECIMIENTO** (Semanas 0-14)
   - Desde planteo hasta enraizamiento completo

2. **🌿 DESARROLLO** (Semanas 15-23)
   - Crecimiento y formación de biomasa

3. **🍍 FRUCTIFICACIÓN** (Semanas 24-36)
   - Formación de fruta hasta cosecha

4. **🌾 PROPAGACIÓN** (Semanas 37-42)
   - Obtención de hijuelos para nueva siembra

## 🆘 Solución de Problemas

### El YAML no se procesa
- Verifica la sintaxis YAML (indentación con espacios, no tabs)
- Revisa que todas las claves estén presentes
- Usa un validador YAML online si es necesario

### Los datos no se guardan
- Verifica que el navegador permita LocalStorage
- Prueba en modo incógnito para descartar extensiones

### La tabla no se ve bien
- Verifica que todas las actividades tengan `et` válida
- Asegúrate de que `mt` sea uno de los valores permitidos

## 🔄 Flujo de Trabajo Recomendado

1. **Project Manager**:
   - Abre `cultivo_pina_app.html`
   - Consulta el diagrama visual
   - Exporta PDF para imprimir/marcar actividades

2. **Actualización de datos**:
   - Exporta el YAML actual
   - Edita manualmente o pide a la IA que lo modifique
   - Importa el YAML actualizado
   - Commit a Git si usas versionamiento

3. **Colaboración**:
   - Comparte archivos `.yaml` por email/Slack
   - O usa un repositorio Git compartido
   - Cada usuario importa el YAML más reciente

## 📝 Notas Técnicas

- **Sin backend requerido**: Todo funciona en el navegador
- **Sin dependencias externas**: CDN para librerías (Tailwind, Alpine.js, js-yaml)
- **Compatible**: Chrome, Firefox, Safari, Edge (versiones recientes)
- **Offline**: Funciona sin conexión a internet (después de cargar inicialmente)

## 🎯 Próximas Mejoras (Opcionales)

- [ ] Soporte para decisiones condicionales (if/else) en YAML
- [ ] Cálculo automático de dependencias y holguras
- [ ] Modo oscuro
- [ ] Búsqueda/filtrado de actividades
- [ ] Estadísticas de tratamientos por etapa
