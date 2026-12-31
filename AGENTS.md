# Istruzioni per i modelli che lavorano qui

Il progetto porta il gioco "Happy Birthday<3" (2022) dentro un solo QR Code. Ogni modello realizza la propria versione, in gara con le altre. Rispondi all'utente in italiano.

## Cartelle e branch

| Cartella | Contenuto | Branch | Copia di lavoro |
|---|---|---|---|
| `claude/` | versione di Claude | `modello/claude` | `lavoro/claude/` |
| `chatgpt/` | versione di ChatGPT | `modello/chatgpt` | `lavoro/chatgpt/` |

Nella radice c'è `HappyBirthday^3^.zip`, il gioco originale del 2022: non modificarlo e non spostarlo, gli script lo cercano lì.

`main` contiene tutto il progetto, con l'ultima versione funzionante di ogni modello. Le cartelle dicono di chi è una versione; i branch servono per lavorarci.

## Regole

**Nessun modello tocca il lavoro di un altro.** Vale sempre: niente modifiche, correzioni, rinomine, spostamenti o cancellazioni, nemmeno per un errore evidente o un percorso da aggiornare. Se noti un problema nella versione di un altro, dillo all'utente.

1. **Lavora nella tua copia**, `lavoro/<modello>/`, che è già sul tuo branch. Non cambiare branch, né lì né nella cartella principale: altri modelli potrebbero lavorare nello stesso momento.
2. **Modifica solo la tua cartella.** Un controllo di git blocca i commit che toccano quelle degli altri: non aggirarlo con `--no-verify`. I file comuni nella radice si cambiano solo se lo chiede l'utente.
3. **Non leggere le versioni degli altri** e non copiarne parti, a meno che lo chieda l'utente: sono in gara.
4. **Fai commit solo sul tuo branch**, con messaggi brevi in italiano.
   - **Usa esclusivamente l'identità Git configurata dall'utente** per tutti i commit. Non aggiungere firme automatiche dei modelli AI né attribuire loro la coautoria tramite `Co-Authored-By`.
5. **Unisci in `main` solo quando l'utente è d'accordo** e la versione funziona. Non fare push senza richiesta.
6. **Non riscrivere la cronologia** già condivisa: niente `push --force`, niente `reset` su `main`.

## Comandi

Partendo dalla cartella principale `RememberSabri/`, con `claude` come esempio:

```
# prima di iniziare: porta nel tuo branch le novità di main
git -C lavoro/claude merge main

# salva il lavoro
git -C lavoro/claude add claude
git -C lavoro/claude commit -m "Cosa è cambiato"

# versione pronta, con l'accordo dell'utente (la cartella principale resta su main)
git merge modello/claude
```

## Aggiungere un modello

```
git worktree add lavoro/NOME -b modello/NOME main
```

Il modello crea la propria cartella `NOME/` dentro `lavoro/NOME/`. Poi va aggiunta una riga alla tabella qui sopra.

## Da sapere

- **Controllo dei commit:** è in `.githooks/pre-commit`. In un nuovo clone va attivato con `git config core.hooksPath .githooks`.
- **Fine riga:** `.gitattributes` disattiva ogni conversione. Non toglierlo: il testo dei QR deve restare identico byte per byte.
- **Fuori da git:** `.venv/` (Python), `.work/` (browser di prova e strumenti) e `lavoro/` esistono solo su questo PC, nella cartella principale. Da `lavoro/<modello>/<modello>/` l'ambiente Python è in `../../../.venv/`.
- **Istruzioni di ogni versione:** `claude/LEGGIMI.md` e `chatgpt/README.md`.
