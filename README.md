# Sims 4 Translator

[![CI](https://github.com/khaoz122/sims4-translator/actions/workflows/ci.yml/badge.svg)](https://github.com/khaoz122/sims4-translator/actions/workflows/ci.yml)

Traduce mods de Los Sims 4. Es gratis para Windows. La app para Mac con chip Apple ya está preparada; el archivo se publicará en Releases cuando GitHub tenga un Mac libre para compilarla.

[Descargar para Windows](https://github.com/khaoz122/sims4-translator/releases/latest/download/Sims4Translator-1.5.3-windows.zip)

![Traduce tus mods](docs/social-preview.png)

Fork de [voky1/sims4-translator](https://github.com/voky1/sims4-translator), con licencia MIT. Esta versión corrige los cortes por el error 429 de Google, puede traducir con IA y añade tu nombre al archivo guardado.

## Cómo se usa

1. Descomprime el zip.
   - En Windows, abre `Sims4Translator-1.5.3.exe`. Si SmartScreen avisa, pulsa **Más información** y luego **Ejecutar de todas formas**.
   - En Mac con chip Apple (M1 o posterior), abre `Sims4Translator-1.5.3.app`. La primera vez macOS puede bloquearlo: clic derecho, **Abrir**, y confirma. Si dice que está dañado, en Terminal escribe `xattr -dr com.apple.quarantine` y arrastra la app al final de esa línea.
2. En **Opciones**, elige el idioma de origen y el de destino.
3. Si quieres, escribe tu nombre en **Nombre del traductor**. El paquete se guardará como `1_Mod_SPA_ES_tunombre`. Si lo dejas vacío, el nombre no cambia.
4. Abre el mod (`.package`).
5. Traduce.
6. Guarda el diccionario si vas a corregir el texto o si el mod se actualiza.
7. Guarda la traducción en un paquete aparte, o finalízala dentro del mod abierto.

No hace falta instalar Python. El archivo lleva el número de versión, por ejemplo `Sims4Translator-1.5.3-windows.zip`. El de Mac, cuando esté publicado, será `Sims4Translator-1.5.3-macos.zip` y no abre en un Mac Intel.

## Publicación

Cada cambio en `main` pasa por una comprobación automática: que el código cargue.

Para publicar una versión se crea una etiqueta `v1.5.4` (el número de `utils/constants.py`). Eso genera el archivo de Windows y, si GitHub tiene un Mac libre, el de Mac. Los dos llevan ese número en el nombre.

## Qué puede hacer

- Guarda las traducciones en diccionarios, para no repetir el trabajo cuando sale una versión nueva del mod.
- Guarda la traducción como un archivo nuevo, o la añade al mod.
- Junta las traducciones de varios mods en un solo archivo.

## Traducción con IA

En **Opciones**:

- **Clave API.** Es tuya. Se guarda solo en `prefs/config.xml`, en este equipo, y no se envía a ningún sitio salvo la dirección que indiques.
- **URL base.** Por defecto `https://api.x.ai/v1` (Grok). Sirve cualquier endpoint compatible con OpenAI `/chat/completions`.
- **Modelo.** Por defecto `grok-4.5`. Cámbialo si tu cuenta usa otro, por ejemplo `grok-4.7`.

Cuando la clave está guardada, **AI** aparece en la lista de motores.

La clave de Grok se crea en [console.x.ai](https://console.x.ai). No es la misma de la suscripción de Grok y hay que añadir un método de pago.

## Desde el código

Si prefieres no usar el ejecutable:

```
pip install -r requirements.txt
python main.py
```

## Idioma de la interfaz

Desde la versión 1.2, los textos de la interfaz están en archivos separados:

`<carpeta del programa>/prefs/interface/`

Para añadir un idioma, coloca ahí un XML nuevo.

## Fuentes

- [Roboto](https://fonts.google.com/specimen/Roboto), licencia [Apache 2.0](fonts/LICENSE-Roboto.txt).
- [JetBrains Mono](https://www.jetbrains.com/lp/mono/), licencia [SIL Open Font License 1.1](fonts/LICENSE-JetBrains.txt).

La idea viene de [xTranslator](https://www.nexusmods.com/skyrimspecialedition/mods/134).
