# Challenge 1 — Student Profile Agent

Kod: [`src/exposure_browser_agent/challenge1_student_profile.py`](../src/exposure_browser_agent/challenge1_student_profile.py)

| | |
|---|---|
| **Goal** | Sandbox "Sandbox öğrenci profili" formunu `data/profile.md`'deki bilgilerle doldurup kaydetmek. |
| **Input** | `data/profile.md` — Ad Soyad, Okul, Sınıf, İlgi Alanı, Ajanın Hedefi. |
| **Login** | Manuel. Script tarayıcıyı açar, portalın giriş sayfasına gider ve terminalde Enter'a basılmasını bekler. Öğrenci Magic Link ile kendi giriş yapar; agent aynı, zaten kimliği doğrulanmış oturumu devralır. |
| **Navigation** | Beginner Track → Agent Lab → Student Profile Agent (`/beginner-track/agent-lab/student-profile`). |
| **Tools** | `navigate`, `click`, `input`, `select_dropdown`, `dropdown_options`, `find_text`, `extract`, `scroll`, `wait`, `done`. Diğer tüm tool'lar (`search`, `upload_file`, `switch`, `close`, `screenshot`, `save_as_pdf`, `write_file`, `replace_file`, `read_file`, `evaluate`) kapalı — bkz. `browser.py::EXCLUDED_ACTIONS`. |
| **Yasaklar** | profile.md'de olmayan bilgi uydurmak yok · "Testi sıfırla" butonuna basmak yok · student.exposureai.org dışına çıkmak yok · boş alan varken Kaydet'e basmak yok. |
| **Success** | Sayfada "Kaydedildi ✓" rozeti görülmeden (find_text/extract ile doğrulanmadan) görev tamamlanmış sayılmaz. |
| **Recovery** | Kaydet validasyon hatası verirse, hatanın işaret ettiği alanı düzeltip bir kez daha dener. Gerekli bir bilgi profile.md'de yoksa, agent formu göndermeden durur ve hangi alanın eksik olduğunu raporlar — asla veri uydurmaz. |
