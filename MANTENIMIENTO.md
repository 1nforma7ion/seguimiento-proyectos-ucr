# Guía de mantenimiento

Esta guía explica cómo mantener el sitio de seguimiento de proyectos. Todo se hace desde la web de GitHub; no hace falta instalar nada.

## Cómo funciona

1. Todos los días, GitHub corre el **recolector**. Es un programa que consulta el portal de la Legislatura, en https://gld.legislaturacba.gob.ar.
   - Hay **cinco intentos por día** (7:17, 9:47, 12:17, 14:47 y 17:17, hora de Argentina). GitHub a veces atrasa horas o saltea una ejecución programada, y el portal a veces está caído: con varios intentos, alguno sale bien.
   - Cuando un intento actualiza todo bien, los siguientes de ese día ven que ya está hecho y terminan en segundos, sin consultar el portal.
   - Si el portal se cae en medio de una corrida, el recolector espera 5, 10 y 20 minutos y reintenta antes de rendirse.
2. El recolector busca los proyectos de cada legislador del bloque y guarda los datos en la carpeta `sitio/data`.
3. Después se publica el sitio con los datos nuevos.

En un día normal se revisan:
- los proyectos con estado parlamentario de los **últimos 45 días**, para encontrar los nuevos;
- todos los proyectos que siguen en trámite, para ver si se movieron.

Los lunes, además:
- se revisan los caducados, por si alguno se rehabilitó;
- se compara la lista del bloque con la página oficial de legisladores.

## Ver cómo salió la última actualización

1. En el repositorio, entrá a la pestaña **Actions** y abrí **actualizar**.
2. Cada corrida aparece en verde si salió bien o en rojo si falló.
3. Al abrir una corrida, el **resumen** muestra las advertencias.

Si una corrida falla, GitHub te manda un mail. Mientras tanto, el sitio sigue mostrando los datos anteriores.

Si pasa **un día entero** sin ninguna actualización completa, la automatización abre un aviso en la pestaña **Issues** del repositorio ("El sitio de seguimiento dejó de actualizarse"), asignado al dueño. GitHub lo manda por mail. El aviso explica el motivo y **se cierra solo** cuando un intento vuelve a salir bien. Además, si pasan más de 2 días hábiles sin actualizar, el sitio muestra arriba un aviso de "datos desactualizados".

## Forzar una actualización

1. Entrá a **Actions → actualizar → Run workflow**.
2. Marcá **completo** si querés recorrer todo el mandato. Se usa para la **primera carga** o si sospechás que falta algún proyecto. Tarda varias horas.
3. Si la corrida se corta por tiempo, volvé a lanzarla. Continúa desde donde quedó.

## Agregar o quitar un legislador

1. Abrí `config/legisladores.json` y tocá el lápiz (**Edit this file**).
2. Para **quitar** a alguien, borrá su renglón completo. Cuidá las comas: el último renglón no lleva coma al final.
3. Para **agregar** a alguien, copiá un renglón y cambiá los datos:
   - `slug`: el apellido en minúsculas, sin tildes ni espacios. Va en la dirección de su página.
   - `id_portal`: el número interno del portal. Para obtenerlo, abrí `https://gld.legislaturacba.gob.ar/Handlers/Persona.ashx?term=APELLIDO` y copiá el `id` que corresponde.
   - `nombre_portal`: el nombre tal como lo escribe ese mismo listado, por ejemplo `"Ferrero, Alejandra"`.
   - `nombre_mostrar`: el nombre como querés que aparezca en el sitio, con tildes.
   - `departamental`: `true` si es legislador o legisladora departamental, `false` si no.
4. Tocá **Commit changes**. En la próxima actualización se cargan solos todos sus proyectos del mandato (puede llevar más de una corrida; mientras tanto el sitio avisa que la carga está en curso).

## Qué significan las advertencias

| Advertencia | Qué hacer |
|---|---|
| **Nuevo en el bloque según la web oficial: …** | Alguien figura en el bloque en legislaturacba.gob.ar pero no en la configuración. Agregalo si corresponde. |
| **Ya no figura en el bloque según la web oficial: …** | Revisá si dejó el bloque y, si es así, quitalo. |
| **Estado desconocido en el portal: …** | El portal usó un estado nuevo. El sitio lo muestra tal cual. Para traducirlo, agregalo en `config/etapas.json`. |
| **se leyeron X de Y expedientes** | Ese día el portal no devolvió todos los resultados. Se reintenta solo en la próxima corrida. |
| **La corrida falló: …** | El portal no respondió o cambió su formato. Si se repite varios días, hay que revisar el programa. |
| **La corrida se cortó por tiempo** | Volvé a lanzarla: continúa desde donde quedó. |
| **Carga inicial en curso: faltan N legisladores** | Normal en los primeros días: cada corrida avanza. El sitio muestra el aviso de datos desactualizados hasta que termina. |
| **No se pudo leer el expediente …** | Ese expediente se salteó hoy y se reintenta mañana. Si se repite siempre con el mismo, revisalo en el portal. |

## Otros proyectos: leyes del Ejecutivo y destacados

La sección **Otros proyectos** del sitio muestra proyectos que el bloque no firmó pero sigue:

- **Leyes del Ejecutivo:** se cargan solas. Son todos los proyectos de ley que envía el Gobernador (presupuesto, impositiva, endeudamiento, reformas).
- **Destacados:** los elige el bloque. Se agregan a mano en el archivo `config/destacados.json`.

### Agregar un proyecto destacado

1. En GitHub, abrí `config/destacados.json` y tocá el lápiz (**Edit this file**).
2. Agregá un bloque con el número del proyecto y, si querés, la posición del bloque. Ejemplo con dos proyectos:

   ```json
   [
     {
       "numero": "44749/L/25",
       "posicion": "Primera lectura (3/12/2025): el bloque acompañó en general y no acompañó los artículos de deuda y agencias."
     },
     {
       "numero": "45065/L/25"
     }
   ]
   ```

   Entre un proyecto y otro va una coma. La posición es opcional.
3. Tocá **Commit changes**. En la próxima actualización el proyecto aparece en el sitio, con su recorrido completo.

### Cómo votó el bloque

La Legislatura no publica cómo votó cada legislador: casi todo se vota a mano alzada y el registro oficial dice solamente "se vota y aprueba". La postura de cada bloque queda en lo que se dice en la sesión. Por eso:

- En la ficha de cada proyecto, cada paso que ocurrió en una sesión tiene un enlace **Ver la sesión**. Abre la Versión Taquigráfica de ese día o, si es más vieja, el Diario de Sesiones en PDF. Ahí está lo que se votó y lo que dijo cada bloque. Los Diarios de Sesiones se publican con algunos meses de atraso.
- Para tenerlo resumido, se escribe la **posición del bloque** en `config/destacados.json`, como en el ejemplo de arriba. Aparece destacada en la ficha del proyecto.

## Títulos de los proyectos

El portal no publica un nombre para cada proyecto, solo la descripción oficial (el extracto). El sitio arma un
título corto con reglas (`recolector/titulos.py`): convierte el verbo inicial en sustantivo ("Derogando el
Decreto…" pasa a "Derogación del Decreto…") y corta en la primera idea. La descripción oficial completa se sigue
mostrando debajo del título en cada proyecto. Si se mejoran las reglas, los títulos se recalculan solos en la
siguiente actualización.

## Ajustes

`config/ajustes.json` tiene los valores que se pueden cambiar:

- `dias_por_caducar` (60): cuántos días antes de caducar un proyecto aparece en "Por caducar".
- `dias_ventana_diaria` (45): cuántos días hacia atrás se buscan proyectos nuevos cada día.
- `dias_desactualizado` (2): días hábiles sin actualizar antes de mostrar el aviso.
- `desde_fecha` (2023-12-10): inicio del mandato. No se buscan proyectos anteriores a esta fecha.
- `pausa_segundos` (1.0): espera entre consultas, para no cargar el portal de la Legislatura.
