# CONTEXTO PARA CLAUDE CODE — Openly (edición de video y páginas web)

Léelo completo antes de hacer cualquier cosa. Responde siempre en español.

## 1. Quién es el usuario y qué es Openly
- Jhoan Esteban Mosquera, Piendamó, Cauca, Colombia. Titular de **Openly**, agencia de soluciones digitales para negocios; atiende toda Latinoamérica.
- Web: https://openlyco.online/ · Cotizar: https://openlyco.online/cotizar/ · Seguimiento: https://openlyco.online/seguimiento/
- Instagram @openly.co (cuenta conectada en Windsor, id 17841465984599625). WhatsApp +57 312 2435828.
- Aún no tiene ventas ni clientes. Estrategia: prueba gratis de 30 días del POS; los videos cierran pidiendo comentar una palabra clave (ZAPATOS, PRUEBA, WEB, etc.).
- Sin precios ni planes fijos: todo por cotización. Pago único (sin mensualidades), hosting y dominio incluidos. Excepción puntual pedida el 5-dic: publicidad de "webs desde $399.999".
- Servicios: webs, tienda virtual, POS (método de pago, más vendidos, horas pico, usuario por empleado), agentes de IA/WhatsApp, agenda de citas, tarjetas de fidelización/cumpleaños/boda, menú/catálogo en 3D y realidad aumentada con fotos reales, vista 3D de productos.
- Diferenciadores a destacar siempre: 3D, realidad aumentada, previsualizar el pedido, probar antes de pagar. Firma de la serie: **"Pruébalo antes de pagar."**
- Identidad: logo hexágono con anillo blanco, azul y turquesa. Colores de contenido: naranja, crema y tinta. Opi es el asistente/mascota del sitio; Chispa es el asistente del sitio nuevo.

## 2. Reglas que NO se negocian
1. **100% gratis**: ninguna herramienta de pago, ni de respaldo.
2. **Destacar**: nada genérico, simple ni básico, nada con "estilo IA/Claude". Cada pieza debe verse distinta a las demás y a la competencia. Usar todos los recursos: 3D, 2D, video plano y no plano, otras perspectivas y ángulos, ganchos distintos entre sí.
3. **Nunca escribir "de ejemplo", "demo de ejemplo" ni "video de ejemplo"** en videos, captions, carruseles ni mensajes. Lo odia. Usar casos y fotos reales. No inventar cifras ni datos.
4. Mucho detalle (fondo, celular, mano, objetos). Voz + efectos de sonido; la música ha quedado apagada en los últimos reels.
5. Entregar solo el MP4 final + la descripción para IG. Guion limpio (solo frases, sin tiempos ni tablas), sin pantalla final del guion.
6. Cada guion se presenta con: estilo, estilo alternativo y imagen de vista previa. El usuario solo da el veredicto; después se programa y publica.
7. Contenido variado (historias reales, mitos y verdades, demos en acción, duelos), no plantillas. Un nicho por semana (semana 1: restaurantes). Un reel y un carrusel por día, más historias. Horarios rotados, ajustar según estadísticas.
8. Solo Instagram (replica a Facebook). TikTok descartado por ahora.
9. Caption de IG: máximo 5 hashtags, UN solo llamado a la acción, sin enlaces.
10. Borrar publicaciones solo si el usuario lo pide.
11. En mensajes a prospectos: primero solo un saludo corto; sin muchos párrafos; listas con emojis sí.

## 3. Estado actual (6-dic-2026)
- Semana 1 (vie 4 – dom 6 dic) programada: reels "Sábado, 7 de la noche", "Duelo", "Plato en 3D"; 3 carruseles; 3 historias. Reel "Un día de tu negocio" programado para el 3-dic.
- **Problema detectado por el usuario**: las historias y carruseles se veían cortados o no se reproducían. Hay que revisar cómo quedaron publicados (formato/recorte) y corregir.
- **Reel de zapatos 3D** (foto real de un Nike, perfil): el usuario dijo que quedó "maluco, simple, básico". No ha dicho cómo lo quiere; esperar sus indicaciones. No publicar.
- Serie "Día N de mi agencia" y la serie de Burger Rayo: la de Burger Rayo se abandonó (infantil).

## 4. Tu rol aquí
El usuario usará Claude Code **solo para edición de video y para crear/actualizar páginas web**. Lo recurrente (guiones, captions, planes, publicación) sigue en la app de Claude.

## 5. Pipeline de video (en `claude-code/pipeline/`)
Formato: 1080×1920, 30 fps, HyperFrames (HTML + GSAP → MP4). Comandos: `node <skills>/hyperframes/scripts/plugin-cli.mjs lint | snapshot --at 5,10 --no-end -o dir | render --quality delivery -o archivo.mp4`.
- Reglas de lint: no animar top/left (usar transforms), no mezclar CSS transform y GSAP en el mismo elemento, RNG con semilla, `fromTo` + `immediateRender:false` en tweens secuenciales, repeticiones finitas. 3D: dibujar dentro del listener `hf-seek` con `e.detail.time`, sin rAF/timers.
- Zonas seguras: nada importante en los 220 px de arriba, los 420 px de abajo (contenido y ≤ 1500) ni a menos de 60 px de los lados. Subtítulos arriba (y≈262), palabra a palabra, con la clave resaltada.
- Cada reel tiene: `guion.json` → `tts.py` (voz Kokoro `em_alex`, genera `voz/fNN.wav` y `duraciones.json`) → `generar.py` (lee `template.html` y escribe `proj/index.html`) → render a `video-mudo.mp4` → `mezclar.py` (+ `sonido.json` con los efectos) → `voz.py` (mezcla, loudnorm −14 LUFS, mux a `video-FINAL.mp4`).
- Los efectos salen de una librería local de sonidos (`sfx-kit`, ~119 MB) que **no está en el repo**; hay que reconstruirla con sonidos libres de licencia o usar otra fuente gratis.
- 3D desde foto (`pipeline/zapato-3d/mkmesh.py` y `zapato.glb`): rembg para recortar el fondo, malla "inflada" desde la silueta con la foto como textura. Sirve de frente y de lado; la parte de atrás es la foto reflejada. En la nube el render 3D tardó ~25 min por no haber GPU; en el computador del usuario debe ir mucho más rápido.
- Los MP4 ya hechos están en este repositorio (`semana1/…`, `reels/…`).

## 6. Hosting de piezas
Repo público `openlycol-wq/openly-videos`; URL raw: `https://raw.githubusercontent.com/openlycol-wq/openly-videos/main/<ruta>`. Se publica con Windsor (`create_video_post`, `create_carousel_post`, `create_story`, solo en la app de Claude, no aquí).

## 7. La web de Openly (para actualizar y crear páginas)
- Sitio **estático** (HTML/CSS/JS vanilla, sin backend ni frameworks), desplegado en **Cloudflare Pages**. Cloudflare Pages admite subidas de hasta 25 MB; un solo zip con todo (el QR dentro de `/qr`).
- Carpeta `/demos` con 30 demos ficticias. Cada demo: portada con foto sin repetir, agente de WhatsApp, personalización (colores, portada, tipografías), recorrido guiado y roles. Referencia en contenido (no en estilo): jmwebservice.online.
- Estilo: debe verse **profesional, con un solo estilo propio y definido, no infantil**. Se renovó con estética de collage a mano (papel crema, rojo intenso, tinta negra, tramas de puntos); mantener identidad coherente. Usar las skills de diseño disponibles (impeccable, frontend-design) e inspiración de 21st.dev. Efecto Liquid Glass: no se puede quitar. Que se vea igual y fluido en todos los dispositivos (celular, tablet, computador, "sitio de escritorio" del teléfono).
- Botón de temas/colores solo visible para el admin. Solo reseñas reales (la única que había era falsa y se quitó); no rotular un "espacio de reseñas".
- Modo para personas fotosensibles, avisado antes de entrar.
- Legal: términos, privacidad, cookies, casillas de aceptación separadas, registro de aceptación, leyes de Colombia.
- Panel **Openly Admin** (`/admin`, `/admin/app`), con Cloudflare Access (correo + PIN). IA con Groq. Cambiar el estado de una cotización avisa al cliente por WhatsApp. Pendiente histórico: error 401 al entrar (verificar que `ADMIN_EMAILS` coincida con el correo del PIN).
- Todo lo de claves, WhatsApp y Cloudflare se configura desde la terminal del usuario; nunca pegar claves en archivos del repo.
- Portafolio: Distridulce (dulcería), web de arepas rellenas, Esencia Perfumería.

## 8. Cómo trabajar
- Empieza leyendo este archivo y `pipeline/`. Pregunta solo lo imprescindible.
- Antes de entregar un video: lint, capturas de momentos clave (nada cortado, nada que se pise), duración correcta y audio revisado.
- Para el estilo, no repitas lo de otros reels: pide al usuario 2–3 referencias o propón estilos claramente distintos entre sí.
