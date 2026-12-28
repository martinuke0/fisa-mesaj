# fisa-mesaj

Write the message the installer actually sends. Firm, person, and phone come from config. The job comes from JSON, usually the output of fisa-oferta plus a client name.

No price in the file means the text refuses to invent one.

Stdlib only. Python 3.11+. No account, no server.

```bash
PYTHONPATH=src python -m fisa_mesaj examples/sample.json
PYTHONPATH=src python -m unittest discover -s tests
```

Edit `config/default.json` for the firm. Do not fork the logic for each client.

Screening numbers only. Not a stamped design and not the AFM guide.

## Suită

https://github.com/martinuke0/fisa-apel
https://github.com/martinuke0/fisa-oferta
https://github.com/martinuke0/fisa-baterie
https://github.com/martinuke0/fisa-dosar
https://github.com/martinuke0/fisa-compat
https://github.com/martinuke0/fisa-teren
https://github.com/martinuke0/fisa-an
https://github.com/martinuke0/fisa-mesaj
https://github.com/martinuke0/fisa-service
https://github.com/martinuke0/fisa-lucrari
