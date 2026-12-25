# The Sims 4 Translator

Fork of [voky1/sims4-translator](https://github.com/voky1/sims4-translator) (MIT). Version 1.5 adds a fix for the Google Translate **429** rate limit and an **AI** engine.

_I don't know much English, so I used a translator to describe it. I'm sorry about that!_

This is a simple program for easy translation of mods for The Sims 4.  

## Features

- The translation of mods can be saved in dictionaries, which saves you from re-translating if new versions are released.
- Saving the translation as a separate file, or adding it directly to the mod.
- Saving translations from multiple mods to a single file.

## Usage Instructions

- In the settings, select the languages you plan to translate from and to.
- Open the mod (*.package)
- Translate.
- Save the dictionary if you plan to edit the translation or are going to translate new versions of the mod.
- Save the translation in a separate package or save the translation immediately in an open mod (finalization).
- Profit.

## AI translation

In Options, fill in:

- **API key** — your own key. It is saved only in `prefs/config.xml` on this computer and is not sent anywhere except the endpoint you choose.
- **Base URL** — default `https://api.x.ai/v1` (Grok). Any OpenAI-compatible `/chat/completions` endpoint works.
- **Model** — default `grok-4.5`. Change it if your account uses another model id (for example `grok-4.7`).

The engine appears in the translate list after the key is saved. Pick **AI**, then translate.

## Ejecutable de Windows

No hace falta instalar Python. En [Releases](https://github.com/khaoz122/sims4-translator/releases) descarga `Sims4Translator-windows.zip`, descomprímelo y abre `Sims4Translator.exe`.

Windows puede mostrar un aviso de SmartScreen porque el programa no está firmado. Pulsa **Más información** y luego **Ejecutar de todas formas**.

## Languages

Starting from version 1.2, the translation of the interface has been made into separate files. They are available in the folder:

`<app path>/prefs/interface/`

To add a new translation, you need to place the XML file with the new translation in this folder.

## Fonts

This project uses the following fonts:
- **[Roboto](https://fonts.google.com/specimen/Roboto)** — Licensed under [Apache 2.0](fonts/LICENSE-Roboto.txt).
- **[JetBrains Mono](https://www.jetbrains.com/lp/mono/)** — Licensed under [SIL Open Font License 1.1 (OFL)](fonts/LICENSE-JetBrains.txt).

## Additional Credits

The idea is taken from the app [xTranslator](https://www.nexusmods.com/skyrimspecialedition/mods/134).