"""Analisis sentimen ulasan bahasa Indonesia berbasis leksikon (offline).

Pendekatan:
- Tokenisasi huruf saja, huruf kecil semua.
- Skor per kata: kata positif +1, kata negatif -1.
- **Stemming sederhana**: kata yang tidak dikenal dicoba dibongkar
  akhiran (-nya, -kan, -an, -i) dan awalan (me-/mem-/men-/meng-/meny-,
  ter-, ber-, pe-/pem-/pen-/peng-/peny-, di-, ke-, per-, se-) termasuk
  varian absorpsi konsonan (memuas -> puas, menyebal -> sebal).
- Negasi ("tidak bagus", "gak ramah") membalik skor kata setelahnya
  (jendela 2 kata sebelum kata bermakna).
- Penguat ("sangat", "banget") mengalikan skor 1.5x.
- Bigram umum ("luar biasa", "terima kasih") dinilai utuh.
- Skor akhir -> label: > 0 positif, < 0 negatif, = 0 netral.

Modul ini tidak punya dependensi eksternal agar ringan dan selalu
tersedia di server produksi.
"""

import re

POSITIVE = set("""
bagus baik hebat mantap mantul mantapjiwa keren kece jos joss
puas senang bahagia gembira riang suka menyenangkan memuaskan menyukai
sempurna indah cantik megah elegan rapi bersih nyaman aman tenang
cepat tangkas sigap cekatan ramah sopan santun sabar
profesional berpengalaman kompeten kreatif inovatif teliti tepat waktu
murah hemat terjangkau mudah gampang praktis efisien berkesan
recommended rekomendasi sukses lancar terbaik tercepat ternyaman termurah
asyik seru asik epic wow juara gemas membantu menolong
berhasil berjalan selamat
loyal disiplin jujur transparan antusias
memuaskan mengesankan membanggakan memuaskan menyenangkan
ajib ajaib istimewa bangga terharu syukur barokah alhamdulillah
komunikatif responsif solutif memahami cocok pantas layak sesuai
gratis rinci jelas terbuka setia andalan favorit primadona
puji sreg meyakinkan menawan memikat menyejukkan menenangkan
oke okey sip mantab pujaan sempurna
dipercaya terpercaya amanah adil prima efektif
good great awesome nice perfect love loved happy satisfied
professional friendly fast helpful excellent amazing best thanks
reliable tidy comfortable worth it recommend recommended
""".split())

NEGATIVE = set("""
jelek buruk lambat lamban telat terlambat mahal rusak kotor berantakan
kusam mengecewakan kecewa gagal salah ribet sulit susah repot
kasar galak lalai ceroboh sembarangan asal parah fatal payah
zonk ambyar scam tipu bohong curang komplain protes error eror
bocor jorok bau kurang minim antri antre kesal marah jengkel
sebel kesel muak benci horor lemot ngelag ngaret berisik sesak
macet takut trauma kapok nyebelin cacat penyok baret aus
pecah rusaknya lelet menyebalkan sebel dongkol bermasalah problem
minus kekurangan kumuh lapuk usang basi acak-acakan setengah-setengah
sekenanya membingungkan bingung ruwet berbelit aneh janggal
mengganggu ganggu delay tertunda tunda menyusahkan susah
menyedihkan sedih menyakitkan sakit ngawur seadanya memalukan malu
menyenaskan menyedihkan keberatan enggan antipati janggal
bad worst poor slow ugly dirty broken rude late expensive
disappointed disappointing terrible horrible useless waste
fail failed annoying uncomfortable noisy angry messy
pembatalan batal gagal
""".split())

NEGATION = set("""
tidak bukan belum jangan tanpa kurang anti gak nggak enggak
ga ndak gak engga tidaklah
""".split())

INTENSIFIER = set("""
sangat amat begitu terlalu paling super sekali banget betul
benar-benar benar betul-betul really very too so most extremely
""".split())

# Bigram yang maknanya utuh sebagai satu satuan.
BIGRAM_POSITIVE = {
    "luar biasa": 1,
    "terima kasih": 1,
    "tepat waktu": 1,
    "puas hati": 1,
    "senang hati": 1,
    "sangat membantu": 1,
    "sesuai ekspektasi": 1,
    "banyak membantu": 1,
    "pelayanan prima": 1,
    "kerja bagus": 1,
    "top banget": 1,
    "recommended banget": 1,
}
BIGRAM_NEGATIVE = {
    "kurang memuaskan": -1,
    "tidak ramah": -1,
    "tidak sesuai": -1,
    "gak sesuai": -1,
    "gak jelas": -1,
    "gak bagus": -1,
    "sangat mengecewakan": -1,
    "banyak masalah": -1,
    "tidak profesional": -1,
    "tidak responsif": -1,
    "tidak berguna": -1,
    "harga mahal": -1,
    "tidak jelas": -1,
    "sangat lambat": -1,
    "buang waktu": -1,
    "sia sia": -1,
    "tidak amanah": -1,
}

# --- stemming sederhana -------------------------------------------------
AWALAN = (
    "meng", "meny", "mem", "men", "peng", "peny", "pem", "pen",
    "ter", "ber", "per", "pe", "di", "ke", "se", "me",
)
AKHIRAN = ("nya", "kan", "an", "i")
KONSONAN = ("b", "p", "t", "d", "k", "s", "g", "f", "c", "j", "l", "r")
_VOKAL = "aiueo"

_TOKEN_RE = re.compile(r"[a-z]+")

# Singkatan/bahasa gaul -> bentuk baku supaya kamus & negasi tetap cocok.
SINGKATAN = {
    "gk": "gak", "gg": "gak", "kagak": "gak", "kaga": "gak",
    "tdk": "tidak", "blm": "belum", "blom": "belum",
    "jlk": "jelek", "jlek": "jelek", "jls": "jelas",
    "bgs": "bagus", "byk": "banyak", "bnyk": "banyak",
    "sngt": "sangat", "bgt": "banget", "bgt2": "banget",
    "smua": "semua", "smw": "semua",
    "dgn": "dengan", "yg": "yang", "utk": "untuk",
    "tp": "tapi", "tpi": "tapi",
    "udh": "sudah", "uda": "sudah", "sdh": "sudah",
    "gpp": "baik", "gapapa": "baik", "gapapapa": "baik",
    "ok": "oke", "mantep": "mantap", "sip": "sip",
    "rempong": "ribet", "bete": "kesel", "nyebelin": "nyebelin",
    "lmot": "lemot", "ngaret": "ngaret", "wor": "parah",
}

LABEL_POSITIVE = "positive"
LABEL_NEGATIVE = "negative"
LABEL_NEUTRAL = "neutral"

_kandidat_cache = {}


def tokenize(text):
    """Ambil daftar kata huruf-kecil, sudah dinormalisasi singkatan gaul."""
    return [
        SINGKATAN.get(tok, tok)
        for tok in _TOKEN_RE.findall((text or "").lower())
    ]


def candidates(word):
    """Bentuk-bentuk dasar yang mungkin dari satu kata (berurutan)."""
    cached = _kandidat_cache.get(word)
    if cached is not None:
        return cached

    hasil = [word]

    # 1) lepas akhiran (-nya, -kan, -an, -i)
    bentuk = [word]
    for akh in AKHIRAN:
        for w in tuple(bentuk):
            if w.endswith(akh) and len(w) - len(akh) >= 4 and w[: -len(akh)] not in bentuk:
                bentuk.append(w[: -len(akh)])

    # 2) lepas awalan tiap bentuk + varian absorpsi konsonan
    for w in bentuk:
        if w != word:
            hasil.append(w)
        for aw in AWALAN:
            if w.startswith(aw) and len(w) - len(aw) >= 3:
                sisa = w[len(aw):]
                if sisa not in hasil:
                    hasil.append(sisa)
                # memuas -> puas, menari -> tari, menyapu -> sapu
                if sisa[:1] in _VOKAL:
                    for k in KONSONAN:
                        varian = k + sisa
                        if varian not in hasil:
                            hasil.append(varian)

    _kandidat_cache[word] = hasil
    return hasil


def _makna(word):
    """Skor satu kata: +1 positif, -1 negatif, 0 tidak bermakna."""
    if word in POSITIVE:
        return 1.0
    if word in NEGATIVE:
        return -1.0
    for bentuk in candidates(word):
        if bentuk in POSITIVE:
            return 1.0
        if bentuk in NEGATIVE:
            return -1.0
    return 0.0


def _konteks(tokens, i):
    """Cari negasi/penguat di dekat kata ke-``i`` (maks 2 kata ke belakang).

    Pencarian berhenti bila ketemu kata bermakna lain, supaya negasi
    tidak salah menimpa kata setelahnya (mis. "gak jelas jelek" --
    "jelek" tidak ikut ke-flip karena "jelas" bermakna di antaranya).
    """
    negasi = penguat = False
    for j in range(i - 1, max(-1, i - 3), -1):
        w = tokens[j]
        if _makna(w) != 0.0:
            break
        if w in NEGATION:
            negasi = True
        elif w in INTENSIFIER:
            penguat = True
    return negasi, penguat


def analyze(text):
    """Kembalikan ``(label, score)`` untuk satu ulasan.

    ``label`` salah satu dari ``positive``/``negative``/``neutral``.
    ``score`` skor mentah (float); makin positif makin puas.
    """
    tokens = tokenize(text)
    total = 0.0
    i = 0
    n = len(tokens)

    while i < n:
        # --- bigram dulu (dua kata berurutan) ---
        if i + 1 < n:
            pair = f"{tokens[i]} {tokens[i + 1]}"
            if pair in BIGRAM_POSITIVE:
                total += BIGRAM_POSITIVE[pair]
                i += 2
                continue
            if pair in BIGRAM_NEGATIVE:
                total += BIGRAM_NEGATIVE[pair]
                i += 2
                continue

        value = _makna(tokens[i])
        if value != 0.0:
            negasi, penguat = _konteks(tokens, i)
            if negasi:
                value = -value
            if penguat:
                value *= 1.5
            total += value

        i += 1

    if total > 0:
        return LABEL_POSITIVE, round(total, 2)
    if total < 0:
        return LABEL_NEGATIVE, round(total, 2)
    return LABEL_NEUTRAL, 0.0


def label_id(label):
    """Label sentimen dalam bahasa Indonesia untuk tampilan."""
    return {
        LABEL_POSITIVE: "Positif",
        LABEL_NEGATIVE: "Negatif",
        LABEL_NEUTRAL: "Netral",
    }.get(label, "Netral")
