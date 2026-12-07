# LizardJudge — historial del servicio

Las notas de administración se leen de este archivo del repositorio instalado.
Una entrada no confirma que la versión haya sido desplegada.

## [2.2.8] - 2026-12-07

### Informe QA prod 2.2.8
- Go vuelve a compilar: la configuración guardada en la base seguía con 3 s de CPU y 5 s reales, y `go build` en frío tarda unos 9 s. La migración `options.0007` sube el límite a 30 s/60 s y 2 GB de memoria, con `-p=1`. Solo cambia la entrada Go si sigue con los valores antiguos; una configuración personalizada se respeta.
- Errores de compilación de Go: ya no se muestran rutas de la instalación (`/usr/lib/go-*`, caché de compilación). Si el compilador muere por el límite del juez («signal: killed»), se muestra un mensaje que dice que no es un error del código.
- Exceso de memoria: si un caso termina en TLE o RE pero la memoria usada alcanza el límite del problema, el veredicto pasa a «Memoria excedida». Así se juzgan los envíos nuevos; los ya juzgados no cambian sin rejuzgar.
- La etiqueta «Dificultad: Fácil» se une a «Dificultad: Baja» (migración `problem.0019`) y al importar cuenta como dificultad baja.

## [2.2.7] - 2026-12-07

### Cuentas
- Registro: el nombre real es obligatorio (3 a 50 caracteres, solo letras con espacios, apóstrofos, puntos o guiones; se quitan los espacios repetidos). El usuario sigue la regla del formulario: 4 a 16 caracteres, letras sin tilde, números, `-` y `_`.
- Límites comunes: correo de hasta 50 caracteres (registro, cambio de correo, recuperación y edición admin) y contraseña de hasta 64. El inicio de sesión, el captcha y el token de recuperación también tienen tope.
- El perfil y la edición admin validan el nombre real con la misma regla; la edición admin admite dejarlo vacío solo para cuentas antiguas o generadas.
- Importar usuarios revisa cada fila (usuario, contraseña, correo y nombre real) y nombra la fila con el problema; no se crea ninguna cuenta si una falla.

### Informe QA del 07/12
- Problemas: los BAS-* pasan a «Baja» y los ALT-* a «Alta» (migración `problem.0018`, solo si seguían en «Media»). Al importar, si el ZIP no trae dificultad ni etiqueta «Dificultad: …», se deduce del prefijo del ID (BAS, MED, ALT).
- Error de compilación: el detalle ya no muestra la ruta interna del juez (`/judger/run/<id>/main.c` → `main.c`), tanto en envíos nuevos como en los guardados.

## [2.2.6] - 2026-12-04

### Cuentas
- Se puede iniciar sesión con el correo además del nombre de usuario. Primero se intenta como usuario; si falla y el texto tiene «@», se busca por correo sin distinguir mayúsculas. Como el correo no es único, solo entra si la contraseña coincide con exactamente una cuenta.

## [2.2.5] - 2026-11-30

### Problemas y juez
- La importación de problemas respeta `"visible": false` del ZIP: los problemas de competencia quedan ocultos de la lista pública y se agregan a cada concurso desde «Agregar problema público». Sin el campo siguen visibles como antes.
- Un ZIP con un ID de problema que ya existe se rechaza con un mensaje que nombra el ID y no importa ninguno de sus problemas (antes respondía «server error»).
- Java se ejecuta con los avisos de la JVM en stderr y con el GC serie: un aviso de la JVM ya no se compara como parte de la salida ni convierte una solución correcta en «Respuesta incorrecta». La migración `options.0006` actualiza el comando guardado solo si es el original.

## [2.2.4] - 2026-11-29

### Cuentas
- El nombre de usuario solo admite letras, números y . _ - @ + (sin espacios, barras ni HTML) al registrarse, importar o generar usuarios; las cuentas existentes no cambian.
- Una lectura que coincide con un cierre de sesión ya no responde 400 (la sesión borrada no se vuelve a guardar).

## [2.2.3] - 2026-11-05

### Tutor
- «Proponer con IA» vuelve a caber en el plazo en el servidor sin GPU: el esquema JSON estricto de 2.2.2 bajaba la generación a menos de 2 tokens/s. Ahora solo se exige un objeto JSON, como en las observaciones.
- Un concepto que el modelo escribe como texto suelto se conserva con una explicación genérica que el docente revisa.

## [2.2.2] - 2026-11-05

### Tutor
- «Proponer con IA» deja de responder `tutor-suggest-unavailable` con enunciados como «Censo entre cuatro bordes»: el modelo devolvía los conceptos como lista de cadenas, con claves distintas o con el JSON cortado, y el motor lo descartaba sin dejar rastro.
- El motor pide la propuesta con un esquema JSON, así que siempre llega con conceptos (nombre y explicación) y las tres pistas, y la saneada en lugar de rechazarla: descarta solo el concepto o la pista inválidos, recorta los textos largos en límite de frase y sustituye una pista que falte por un texto genérico que el docente revisa. Los bloques de código y las soluciones siguen rechazándose.
- El reintento pide solo los tokens que caben en el tiempo restante, reutiliza el prompt en la caché del modelo y cada petición usa una semilla nueva.
- Cada propuesta rechazada queda en `docker logs` del motor con el motivo y un recorte de la salida (`TUTOR_LOG_LEVEL=INFO` añade las saneadas).

## [2.2.1] - 2026-11-05

### Tutor
- «Proponer con IA» tiene su propio límite de tiempo (90 s en el motor, 100 s en el backend) en lugar del de las observaciones: en el servidor sin GPU el borrador tardaba más que ese límite y nunca llegaba al docente.
- Los borradores piden salidas más cortas (2 o 3 conceptos, explicaciones y pistas de una frase) y el motor atiende una sola sugerencia a la vez para no dejar sin ranura las observaciones a estudiantes.
- La ruta de la sugerencia espera hasta 110 s en el proxy del backend; el resto de la API mantiene 60 s.

## [2.2.0] - 2026-11-05

### Tutor
- Sugerencias con IA para el docente: borradores de conceptos y pistas a partir del enunciado, que se revisan y guardan como borrador sin llegar al estudiante.
- Respuestas del tutor más rápidas: enunciado y código acotados antes de consultar al motor, con menos texto generado.

### Concursos
- Un concurso sin envíos puede borrarse junto con sus problemas, anuncios y clasificaciones.
- Si el concurso tiene envíos solo puede ocultarse, para conservar el historial.

## [2.1.0] - 2026-11-05

### Tutor
- Diagnósticos accionables según veredicto, lenguaje, mensaje del compilador y señal de ejecución.
- Motor generativo aprobado como complemento de las explicaciones, con filtro de calidad y respaldo determinista.
- Pistas y conceptos siguen siendo los configurados por el docente.

## [2.0.0] - 2026-10-25

### Administración
- Casos de prueba privados editables como texto, con límites y control de permisos.
- SMTP y Resend configurables desde administración, sin exponer la clave guardada.
- Prueba de correo con errores comprensibles y protección de credenciales.

### Plataforma
- Django 5.2 y migraciones compatibles con el historial privado del juez.
- Tutor, sesiones de práctica, logros y controles de acceso.
- Historial de cambios del repositorio y versión instalada consultables desde la aplicación.
