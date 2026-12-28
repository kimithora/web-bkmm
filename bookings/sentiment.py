"""Analisis sentimen ulasan bahasa Indonesia berbasis leksikon (offline).

Pendekatan sederhana namun efektif untuk ulasan pendek:
- Tokenisasi huruf saja, huruf kecil semua.
- Skor per kata: kata positif +1, kata negatif -1.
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
bagus baik benar hebat mantap mantul mantapjiwa keren kece jos joss
puas senang bahagia gembira riang suka menyenangkan memuaskan menyukai
sempurna indah cantik megah elegan rapi bersih nyaman aman tenang
cepat tangkas sigap cekatan ramah sopan santun sabar baik hati
profesional berpengalaman kompeten kreatif inovatif teliti tepat waktu
murah hemat terjangkau mudah gampang praktis efisien berkesan
recommended rekomendasi sukses lancar terbaik tercepat ternyaman termurah
asyik seru asik epic wow juara gemas memuaskan membantu menolong
berhasil berjalan selamat terima kasih puas hati senang hati
loyal disiplin jujur transparan ramah tamah antusias sigap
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
macet takut trauma kapok nyebelin cacat penyok baret aus pecah rusaknya lelet
bad worst poor slow ugly dirty broken rude late expensive
disappointed disappointing terrible horrible useless waste
fail failed annoying uncomfortable noisy angry messy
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
}
BIGRAM_NEGATIVE = {
    "kurang memuaskan": -1,
    "tidak ramah": -1,
    "tidak sesuai": -1,
    "sangat mengecewakan": -1,
    "banyak masalah": -1,
    "tidak profesional": -1,
    "tidak responsif": -1,
    "tidak berguna": -1,
    "harga mahal": -1,
}

_TOKEN_RE = re.compile(r"[a-z]+")

LABEL_POSITIVE = "positive"
LABEL_NEGATIVE = "negative"
LABEL_NEUTRAL = "neutral"


def tokenize(text):
    """Ambil daftar kata huruf-kecil dari teks bebas."""
    return _TOKEN_RE.findall((text or "").lower())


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

        tok = tokens[i]
        value = 0.0
        if tok in POSITIVE:
            value = 1.0
        elif tok in NEGATIVE:
            value = -1.0

        if value != 0.0:
            window = tokens[max(0, i - 2):i]
            if any(w in NEGATION for w in window):
                value = -value
            if any(w in INTENSIFIER for w in window):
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
