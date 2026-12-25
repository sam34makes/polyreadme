# polyreadme

**Il tuo README tradotto consiglia ancora i comandi dell'anno scorso.**

[English](README.md) · [فارسی](README.fa.md)

Con gli LLM è facile pubblicare un README in 20 lingue. Dopo, però, nessuno controlla le traduzioni. La versione inglese riceve un nuovo comando di installazione, una nuova versione minima e una sezione sulla sicurezza, mentre le traduzioni restano in silenzio a quelle vecchie.

polyreadme confronta ogni traduzione con l'originale e segnala i **fatti** che non coincidono: comandi, versioni, link, codice e intere sezioni. Non giudica lo stile, non chiama nessun modello, non richiede chiavi API e non ha dipendenze.

```console
$ pip install git+https://github.com/sam34makes/polyreadme
$ polyreadme
```

L'[esempio](tests/example) è in questo repository. Il file persiano scrive `۳.۸`: le cifre vengono riconosciute in qualsiasi alfabeto.

## Usarlo su GitHub

```yaml
# .github/workflows/translations.yml
name: Translations
on: [pull_request]
permissions:
  contents: read
jobs:
  polyreadme:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: sam34makes/polyreadme@v0.1.0
        with:
          fail: false   # remove this line to make errors block the pull request
```

Gli errori appaiono nella pull request accanto alle righe interessate, e una tabella finisce nel riepilogo del job. Inizia con `fail: false`: un progetto con traduzioni vecchie avrà un po' di lavoro arretrato.

## Usarlo sul computer

```console
$ polyreadme                              # README.md and every translation near it
$ polyreadme docs/guide.md docs/guide.fr.md
$ polyreadme --all --format json
$ polyreadme --ignore 'example\.com'      # skip facts that match, can be repeated
```

Trova da solo `README.fa.md`, `README_zh-CN.md`, `docs/README.it.md`, `i18n/de/README.md` e simili. Il codice di uscita è 1 se ci sono errori, altrimenti 0. Con `--strict` contano anche le note.

Se traduci con un LLM, eseguilo sul risultato prima del commit.

## Errori e note

- **Errore:** un comando in un blocco di codice, o una versione, è diverso da quello che si trova nello stesso punto dell'originale.
- **Nota:** qualcosa manca, è in più, o è diverso dove conta meno, come un link.

Ciò che un traduttore deve cambiare non è un errore: commenti, `your-branch-name`, `<your name>`, parole tra virgolette, `/en/` che diventa `/fr/` nei link, `guide-en.md` che diventa `guide-fr.md`.

## Quanto funziona bene?

La versione 0.1.0 è stata provata su 80 progetti pubblici mai usati durante lo sviluppo, con 361 traduzioni. Le versioni successive leggono più comandi, e la prova non è stata ripetuta.

- Ha segnalato 343 dei 366 errori inseriti apposta in traduzioni reali (94%).
- Circa metà degli avvisi sono problemi reali: su 20, un giudice AI indipendente ne ha considerati 11 reali, 6 innocui e 3 confronti sbagliati. Leggi quindi ogni avviso prima di correggere.
- In 9 progetti su 80 una traduzione contraddice il proprio README inglese. In [uno](https://github.com/Zfinix/eleven/tree/86779a6964e8c7f7ac350da19423987e2be341be) tutte le 18 traduzioni danno ancora un vecchio indirizzo per lo script di installazione.

I [risultati](results/RESULTS.md) elencano tutti gli avvisi, con i link.

## Cosa non fa

- Non controlla se la traduzione è buona, o se dice il contrario dell'originale.
- Presume che l'originale sia corretto. A volte è la traduzione ad avere ragione.
- Confronta i fatti in base alla loro posizione nel file. Se la traduzione ha un ordine diverso, un comando sbagliato può diventare una nota.
- Non apre i link e non confronta quelli relativi.
- Legge il codice tra righe ` ``` ` o `~~~`. Il codice solo rientrato, o dentro `<pre>`, non viene controllato.
- Controlla le versioni con un punto accanto a un nome con la maiuscola, come `Python 3.12`. Salta `Node 18`, `node 18.2`, "Python version 3.12" e le versioni alla fine di una cella di tabella.

## Lavori collegati

- [Adejumo et al.](https://arxiv.org/abs/2508.02497) hanno tradotto 50 README in tedesco con due LLM. Hanno trovato errori negli URL nel 14% e nel 32% dei casi, e nel codice nel 2% e nel 18%.
- [readme-i18n-sentinel](https://github.com/sugurutakahashi-1234/readme-i18n-sentinel) controlla che una traduzione abbia le stesse sezioni, posizioni e numero di righe e, con un'opzione, blocchi di codice identici.
- [Co-op Translator](https://github.com/Azure/co-op-translator) traduce Markdown con un servizio LLM e salva un hash dell'originale, così può dire quali delle sue traduzioni sono vecchie. polyreadme non salva nulla, quindi funziona anche con traduzioni fatte a mano o con altri strumenti.

## Informazioni

Creato da [Amir Hashemi](https://github.com/sam34makes), studente di medicina a Napoli, con strumenti AI. Licenza MIT. Vedi [CONTRIBUTING.md](CONTRIBUTING.md).
