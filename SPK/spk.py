import customtkinter as ctk
from tkinter import messagebox

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


# ==========================================
# 1. FUNGSI KEANGGOTAAN (FUZZIFIKASI)
# ==========================================
def permintaan_turun(x: float) -> float:
    if x <= 100:
        return 1.0
    elif x >= 500:
        return 0.0
    else:
        return (500.0 - x) / (500.0 - 100.0)


def permintaan_naik(x: float) -> float:
    if x <= 100:
        return 0.0
    elif x >= 500:
        return 1.0
    else:
        return (x - 100.0) / (500.0 - 100.0)


def persediaan_sedikit(y: float) -> float:
    if y <= 10:
        return 1.0
    elif y >= 60:
        return 0.0
    else:
        return (60.0 - y) / (60.0 - 10.0)


def persediaan_banyak(y: float) -> float:
    if y <= 10:
        return 0.0
    elif y >= 60:
        return 1.0
    else:
        return (y - 10.0) / (60.0 - 10.0)


# ==========================================
# 2. FUNGSI INVERS OUTPUT (TSUKAMOTO)
# ==========================================
def z_berkurang(alpha: float) -> float:
    # (700 - z) / 500 = alpha -> z = 700 - alpha * 500
    z = 700.0 - (alpha * 500.0)
    return max(200.0, min(700.0, z))


def z_bertambah(alpha: float) -> float:
    # (z - 200) / 500 = alpha -> z = 200 + alpha * 500
    z = 200.0 + (alpha * 500.0)
    return max(200.0, min(700.0, z))


# ==========================================
# 3. PROSES INFERENSI & DEFUZZIFIKASI
# ==========================================
def hitung_fuzzy_tsukamoto(x: float, y: float):
    mu_turun = permintaan_turun(x)
    mu_naik = permintaan_naik(x)
    mu_sedikit = persediaan_sedikit(y)
    mu_banyak = persediaan_banyak(y)

    # Rule Base (R1 - R4)
    # R1: IF Permintaan TURUN AND Persediaan BANYAK THEN Pengadaan BERKURANG
    a1 = min(mu_turun, mu_banyak)
    z1 = z_berkurang(a1)

    # R2: IF Permintaan TURUN AND Persediaan SEDIKIT THEN Pengadaan BERKURANG
    a2 = min(mu_turun, mu_sedikit)
    z2 = z_berkurang(a2)

    # R3: IF Permintaan NAIK AND Persediaan BANYAK THEN Pengadaan BERTAMBAH
    a3 = min(mu_naik, mu_banyak)
    z3 = z_bertambah(a3)

    # R4: IF Permintaan NAIK AND Persediaan SEDIKIT THEN Pengadaan BERTAMBAH
    a4 = min(mu_naik, mu_sedikit)
    z4 = z_bertambah(a4)

    total_alpha = a1 + a2 + a3 + a4
    if total_alpha == 0:
        z_crisp = 0.0
    else:
        z_crisp = (a1 * z1 + a2 * z2 + a3 * z3 + a4 * z4) / total_alpha

    z_bulat = round(z_crisp)
    return {
        "z_crisp": z_crisp,
        "z_bulat": z_bulat,
        "a1": a1,
        "a2": a2,
        "a3": a3,
        "a4": a4,
        "z1": z1,
        "z2": z2,
        "z3": z3,
        "z4": z4,
    }


# ==========================================
# 4. ANTARMUKA GRAFIS (CUSTOMTKINTER)
# ==========================================
class FuzzyCafeApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Fuzzy Cafe")
        self.geometry("460x600")
        self.resizable(False, False)

        # Header
        lbl_title = ctk.CTkLabel(
            self,
            text="Fuzzy Cafe",
            font=ctk.CTkFont(size=26, weight="bold"),
        )
        lbl_title.pack(pady=(24, 2))

        lbl_subtitle = ctk.CTkLabel(
            self,
            text="Prediksi Pengadaan Bahan Baku dengan Fuzzy Tsukamoto",
            font=ctk.CTkFont(size=13),
            text_color="gray40",
        )
        lbl_subtitle.pack(pady=(0, 20))

        # Card Input
        card_input = ctk.CTkFrame(self, corner_radius=14)
        card_input.pack(padx=28, pady=6, fill="x")

        lbl_section = ctk.CTkLabel(
            card_input,
            text="Data Operasional Cafe",
            font=ctk.CTkFont(size=15, weight="bold"),
        )
        lbl_section.pack(anchor="w", padx=18, pady=(14, 10))

        lbl_permintaan = ctk.CTkLabel(
            card_input,
            text="Permintaan Operasional (unit)",
            font=ctk.CTkFont(size=13),
        )
        lbl_permintaan.pack(anchor="w", padx=18, pady=(4, 4))

        self.entry_permintaan = ctk.CTkEntry(
            card_input, height=36, font=ctk.CTkFont(size=14)
        )
        self.entry_permintaan.insert(0, "400")
        self.entry_permintaan.pack(padx=18, pady=(0, 10), fill="x")

        lbl_persediaan = ctk.CTkLabel(
            card_input,
            text="Persediaan Bahan Baku di Gudang (unit)",
            font=ctk.CTkFont(size=13),
        )
        lbl_persediaan.pack(anchor="w", padx=18, pady=(4, 4))

        self.entry_persediaan = ctk.CTkEntry(
            card_input, height=36, font=ctk.CTkFont(size=14)
        )
        self.entry_persediaan.insert(0, "30")
        self.entry_persediaan.pack(padx=18, pady=(0, 16), fill="x")

        # Tombol Hitung
        btn_hitung = ctk.CTkButton(
            self,
            text="HITUNG PENGADAAN",
            height=42,
            corner_radius=10,
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.proses_hitung,
        )
        btn_hitung.pack(padx=28, pady=14, fill="x")

        # Card Hasil
        card_hasil = ctk.CTkFrame(self, corner_radius=14)
        card_hasil.pack(padx=28, pady=6, fill="both", expand=True)

        lbl_hasil_header = ctk.CTkLabel(
            card_hasil,
            text="Hasil Pengadaan Bahan Baku",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="gray35",
        )
        lbl_hasil_header.pack(pady=(16, 4))

        self.lbl_hasil_unit = ctk.CTkLabel(
            card_hasil,
            text="498 unit",
            font=ctk.CTkFont(size=28, weight="bold"),
        )
        self.lbl_hasil_unit.pack(pady=(0, 8))

        self.lbl_detail_input = ctk.CTkLabel(
            card_hasil,
            text="Permintaan : 400 unit  |  Persediaan : 30 unit",
            font=ctk.CTkFont(size=12),
            text_color="gray40",
        )
        self.lbl_detail_input.pack()

        self.lbl_detail_alpha = ctk.CTkLabel(
            card_hasil,
            text="a1 = 0.25  a2 = 0.25  a3 = 0.40  a4 = 0.60",
            font=ctk.CTkFont(size=12),
            text_color="gray40",
        )
        self.lbl_detail_alpha.pack(pady=(2, 4))

        self.lbl_detail_z = ctk.CTkLabel(
            card_hasil,
            text="Z = 498.33 (dibulatkan 498 unit)",
            font=ctk.CTkFont(size=12),
            text_color="gray45",
        )
        self.lbl_detail_z.pack(pady=(0, 14))

    def proses_hitung(self):
        try:
            x = float(self.entry_permintaan.get().strip().replace(",", "."))
            y = float(self.entry_persediaan.get().strip().replace(",", "."))
        except ValueError:
            messagebox.showerror(
                "Input Tidak Valid",
                "Masukkan angka yang valid untuk Permintaan dan Persediaan.",
            )
            return

        if x < 0 or y < 0:
            messagebox.showerror(
                "Input Tidak Valid",
                "Nilai permintaan dan persediaan tidak boleh negatif.",
            )
            return

        hasil = hitung_fuzzy_tsukamoto(x, y)

        self.lbl_hasil_unit.configure(text=f"{hasil['z_bulat']} unit")
        self.lbl_detail_input.configure(
            text=f"Permintaan : {x:g} unit  |  Persediaan : {y:g} unit"
        )
        self.lbl_detail_alpha.configure(
            text=(
                f"a1 = {hasil['a1']:.2f}  a2 = {hasil['a2']:.2f}  "
                f"a3 = {hasil['a3']:.2f}  a4 = {hasil['a4']:.2f}"
            )
        )
        self.lbl_detail_z.configure(
            text=f"Z = {hasil['z_crisp']:.2f} (dibulatkan {hasil['z_bulat']} unit)"
        )


if __name__ == "__main__":
    app = FuzzyCafeApp()
    app.mainloop()