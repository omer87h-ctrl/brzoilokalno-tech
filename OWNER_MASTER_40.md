# TECH dio vlasničkog naloga #40 — 6. decembar 2026.

Nalog: https://github.com/omer87h-ctrl/BL-Clea7-by-brzoilokalno/issues/40

Promjene su samo u zasebnom `brzoilokalno-tech`. Glavna aplikacija i izvorni
`brzoilokalno-website` nisu promijenjeni. Javna objava članaka nije pokrenuta.

- Zaključani TECH izvor ima162 datoteke/1.002.556bytes na
  `c8dc42ebaeb02f476f5db2c8756f82d018e9ab48`. `fetch_pinned_tech.py` preuzima samo
  taj javni poddirektorij i provjerava svaku Git blob identifikaciju i veličinu.
  Lokalni izvor/build su ignorisani u Gitu. Nije napravljen checkout glavne aplikacije.
- Novi Store overlay koristi stvarne postojeće metapodatke, najviše36 kartica
  istovremeno, pretragu/kategorije/platforme, trajni URL upit, pristupačnu
  paginaciju i sigurne vanjske poveznice; ne rehostuje instalere.
- Katalog ima **27 zapisa**. Stvarni HEAD20 potvrđenih odgovora/7 nepotvrđenih
  ne dokazuje prava distribucije, trenutnu verziju ili sigurnost instalera.
  `audit_store.py` ih zato ne proglašava nezavisno provjerenim softverom.
- Stvarni browser test prošao pretragu/link/ponovni ulaz/prazan prikaz i
  zasebnih15.001 **sintetičkih** zapisa sa ograničenim DOM-om. Sintetički zapisi
  nisu u katalogu ili izdanju. Cilj15.000+ stvarno provjerenih zapisa ostaje otvoren.
- Share kartica igre dobila je mobilni prikaz; originalni1200×630 izvoz je
  očuvan.62 postojećih testova igre prošla su bez mijenjanja save formata.
- CI za PR provjerava novi Store i originalnu igru. Ovaj checkpoint nije dokaz
  da je cijeli TECH ili cijeli OWNER MASTER završen ili javno isporučen.

Dokazi: `evidence/owner-master-20261206/`. Novi build čeka redovnu pregledanu
promociju, a kompletni Forum/Watch/Discovery/Biblioteka putevi ostaju u inventaru
za nastavak. `release.json` i pin izvora nisu mijenjani.
