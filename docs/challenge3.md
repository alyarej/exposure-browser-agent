# Challenge 3 — Job Application Agent

Kod: [`src/exposure_browser_agent/challenge3_job_applications.py`](../src/exposure_browser_agent/challenge3_job_applications.py)

| | |
|---|---|
| **Goal** | `data/job_profile.md`'deki tek bir profille 10 farklı, birbirine benzeyen ama aynı olmayan internship formunu tamamlamak. |
| **Input** | `data/job_profile.md` — Full Name, Email, School, Grade, Graduation Year, GitHub URL, LinkedIn URL, Interests, Favorite Project, Short Bio, Why I want to intern, What I want to learn, Preferred Area/Role Interest. Phone Number ve Expected Salary gibi optional alanlar bilerek dahil edilmeyebilir. |
| **Login** | Manuel. Aynı browser session, tüm turlar boyunca `keep_alive=True` ile açık tutulur. |
| **Navigation** | Beginner Track → Agent Lab → Job Application Agent (`/beginner-track/agent-lab/job-applications`). |
| **Tools** | `navigate`, `click`, `input`, `select_dropdown`, `dropdown_options`, `find_text`, `extract`, `scroll`, `wait`, `done`. Aynı kısıtlı liste. |
| **Yasaklar** | job_profile.md'de olmayan bilgi uydurmak yok (optional alan → boş bırak) · zaten "Completed" olan karta dokunmak yok · bir turda birden fazla başvuru işlemek yok · "Testi sıfırla" yok · portal dışına çıkmak yok. |
| **Success** | Hem "Challenge Complete ✓" hem "10 / 10 Applications Submitted" mesajları görülmeden görev tamamlanmış sayılmaz — ayrı bir doğrulama turunda find_text/extract ile teyit edilir. |
| **Recovery** | Tek bir uzun agent çalıştırması yerine **Python döngüsü**: her tur canlı sayfadaki "Applications Completed X / 10" sayacını okur, sıradaki tek "Not Started" başvuruyu tamamlar, listeye döner. Script yarıda kesilip yeniden çalıştırılırsa, ilerleme agent'ın hafızasında değil sayfanın kendi state'inde tutulduğu için zaten "Completed" olan başvurular asla tekrar yapılmaz. Gerekli bir bilgi eksikse o formu göndermeden durur ve raporlar. |

## Neden Python döngüsü, tek bir agent.run() değil?

Brief açıkça "Uzun Challenge 3 yarıda kalırsa Completed başvuruları tekrar
yapmadan devam edebilmeli" diyor. Tek, çok uzun bir `agent.run()` çağrısına
güvenmek yerine, her round için yeni ve odaklı bir `Agent` başlatılır; her
round'un tek görevi "sıradaki Not Started başvuruyu bul ve tamamla" ve
sonucu yapısal (Pydantic `RoundResult`) olarak raporlamaktır. Devam/durma
kararı, agent'ın kendi hafızasına değil, her round'da yeniden okunan canlı
sayfa durumuna dayanır.
