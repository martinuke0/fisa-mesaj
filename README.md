# fisa-mesaj

The WhatsApp the installer actually sends, in the firm's name, with no invented price.

## Pe scurt

Scrii mesajul pe care instalatorul chiar îl trimite, cu numele firmei, al omului și cu telefonul din config.
Jobul vine dintr-un JSON: de obicei numele clientului și cifrele deja calculate, de exemplu din fisa-oferta.
Factura lunară e obligatorie. Fără ea nu iese niciun text.
Dacă în fișier nu este prețul (net_lei), mesajul spune că îl confirmi după ce îl treci în fișă.
Nu inventează o sumă din memorie și nu rotunjește un preț care nu există.
Textul e în română, gata de lipit în WhatsApp: salut, factură, preț sau refuz, estimare, douăzeci de minute.
Nu ține clienți, nu trimite nimic și nu înlocuiește un CRM.
Rulează local, fără cont și fără server, doar cu biblioteca standard din Python.

## Cum îl arăți

```bash
PYTHONPATH=src python3 -m fisa_mesaj examples/sample.json
```

Îi dai pe Popescu, factura 450, kitul monofazat 5,5 kW, 30000 lei și 2100 lei în primul an.
Îți răspunde mesajul: factură de aproximativ 450 lei, preț de lucru 30000 lei, estimare 2100 lei, Alex de la Firma ta, 07xx xxx xxx.
Firma schimbă numele firmei, omul și telefonul în `config/default.json`.

## Problem

The quote numbers often exist and the message does not. Someone retypes it from memory, the firm name drifts, and a price that was never written down still gets sent. This writes one Romanian text from the job JSON and from the firm block in config. The same file, the same phone, the same refusal when the price is missing.

## What you get

A JSON object on stdout: `{"text": "..."}`. `text` is the message, lines joined by newlines, ready to paste. Nothing is sent.

The lines, in order:

1. `Bună ziua, {client}, sunt {person} de la {firm}.` Without a client name, the greeting is just `Bună ziua`.
2. `Am notat o factură de aproximativ {monthly_bill} lei.` The bill is rounded to an integer.
3. The price, or a refusal. If `net_lei` is missing, null, or 0, the line is exactly `Îți confirm prețul după ce îl trec în fișă. Nu vreau să-ți dau o cifră din memorie.` The tool will not invent a price. If `net_lei` is present and non-zero, the line names the kit (or `Sistemul` when `kit_name` is empty), adds ` ({kwp} kW)` when `kwp` is present, and states `round(net_lei)` lei as today's working price.
4. Only when `year_one_lei` is present and non-zero: a first-year figure, marked as a discussion estimate and not a design, and only if shade does not cut production.
5. `Putem trece 20 de minute, fără obligație.`
6. `{person}` or `{person}, {phone}` when a phone is configured.

Stdlib only. Python 3.11+. No account and no server.

## Run

From the repository root, so `config/default.json` supplies firm, person, and phone:

```bash
PYTHONPATH=src python3 -m fisa_mesaj examples/sample.json
PYTHONPATH=src python3 -m fisa_mesaj < examples/sample.json
make run
make test
```

`--config path/to.json` is tried first. Otherwise the tool reads `./config/default.json`, then `config/default.json` beside the source tree.

The input is one JSON object. Decimals use a dot. A typical input is the fisa-oferta result plus a client name. This tool does not compute the price.

| Field | Required | Meaning |
| --- | --- | --- |
| `monthly_bill` | yes | Monthly bill, in lei. Rounded in the text. |
| `client` | no | Name placed after `Bună ziua`. Blank is the same as missing. |
| `net_lei` | no | Working price in lei. Leave it out and the text refuses to invent one. `0` and `null` do the same. |
| `kit_name` | no | Kit label, used only when a price is present. Default `Sistemul`. |
| `kwp` | no | Printed as `(x kW)` only when a price is present. |
| `year_one_lei` | no | First-year lei figure. Left out of the text when missing or 0. |

## Configure

Edit `config/default.json` for the firm. Do not fork the code per client. These are the only keys.

| Key | If missing or blank | What it does |
| --- | --- | --- |
| `firm` | `Firma ta` | Company name in the first sentence: `sunt {person} de la {firm}`. Replace the placeholder before a real message goes out. |
| `person` | `eu` | The human who signs. Used in the first sentence and again on the last line. The default file sets this to `Alex`. |
| `phone` | last line is only the name | Phone on the last line, after a comma: `{person}, {phone}`. Whitespace is stripped. The default `07xx xxx xxx` is a placeholder, not a number to send. |

`firm` is who the client thinks they are talking to. `person` is the colleague who will actually take the twenty minutes. `phone` is how they call back after the WhatsApp. Empty strings fall through to the defaults above, so a half-filled config still produces a sentence, but it will say `Firma ta` until you set it.

Unknown keys are ignored.

## Example

`examples/sample.json` is the input. `examples/sample.out.json` is the stdout of this command, from the repo root, with the default firm block:

```bash
PYTHONPATH=src python3 -m fisa_mesaj examples/sample.json > examples/sample.out.json
```

Input (`examples/sample.json`):

```json
{
  "client": "Popescu",
  "monthly_bill": 450,
  "kit_name": "Kit monofazat 5,5 kW",
  "kwp": 5.5,
  "net_lei": 30000,
  "year_one_lei": 2100
}
```

Output (`examples/sample.out.json`):

```json
{
  "text": "Bună ziua, Popescu, sunt Alex de la Firma ta.\nAm notat o factură de aproximativ 450 lei.\nKit monofazat 5,5 kW (5.5 kW) iese, la prețul de lucru de azi, în jur de 30000 lei.\nEstimare de discuție, nu proiect: cam 2100 lei în primul an, dacă umbra nu taie producția.\nPutem trece 20 de minute, fără obligație.\nAlex, 07xx xxx xxx"
}
```

The same `text`, as you would paste it:

```text
Bună ziua, Popescu, sunt Alex de la Firma ta.
Am notat o factură de aproximativ 450 lei.
Kit monofazat 5,5 kW (5.5 kW) iese, la prețul de lucru de azi, în jur de 30000 lei.
Estimare de discuție, nu proiect: cam 2100 lei în primul an, dacă umbra nu taie producția.
Putem trece 20 de minute, fără obligație.
Alex, 07xx xxx xxx
```

`kwp` is printed with a dot (`5.5`) because that is the JSON number. The kit name keeps the comma you typed (`5,5`). Firm, person, and phone are the placeholders in `config/default.json`: `Firma ta`, `Alex`, `07xx xxx xxx`.

The same bill with no `net_lei` does not exit 2. The price line becomes the refusal, and no lei amount is guessed:

```text
Îți confirm prețul după ce îl trec în fișă. Nu vreau să-ți dau o cifră din memorie.
```

## Deploy

Deploying for a paying client needs a commercial license; evaluation and private edits are free. See LICENSE.

No third-party dependencies. The install is this project.

Virtualenv, from the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install .
fisa-mesaj examples/sample.json
```

Docker. The image workdir is `/app`, which still has `config/` and `examples/`:

```bash
docker build -t fisa-mesaj .
docker run --rm fisa-mesaj examples/sample.json
docker run --rm -i fisa-mesaj < examples/sample.json
```

## Exit codes

| Code | When | JSON |
| --- | --- | --- |
| 0 | The message was written, including when it refuses to invent a price. | `{"text":"..."}` on stdout. |
| 2 | Bad input. | `{"error":"..."}` on stderr. No traceback. Stdout empty. |

`monthly_bill` is required. `net_lei` is not. Leaving the price out is a normal success: the text says the price will be confirmed after it is written on the sheet.

Exit 2 covers broken JSON, a value that is not an object, a missing `monthly_bill`, a bill that is not a number, an unreadable path, and a config file that is missing or not JSON.

```bash
printf '%s' '{}' | PYTHONPATH=src python3 -m fisa_mesaj
```

stderr:

```json
{"error": "Lipsește câmpul obligatoriu: monthly_bill"}
```

## What this is not

This is not a CRM. It does not store the client, the thread, the visit, or the invoice, and it does not send the WhatsApp. It is not a quoting tool either. The price has to already be in the file, usually from fisa-oferta. No `net_lei` means no number.

## Suită

- https://github.com/martinuke0/fisa-apel
- https://github.com/martinuke0/fisa-oferta
- https://github.com/martinuke0/fisa-baterie
- https://github.com/martinuke0/fisa-dosar
- https://github.com/martinuke0/fisa-compat
- https://github.com/martinuke0/fisa-teren
- https://github.com/martinuke0/fisa-an
- https://github.com/martinuke0/fisa-mesaj
- https://github.com/martinuke0/fisa-service
- https://github.com/martinuke0/fisa-lucrari
