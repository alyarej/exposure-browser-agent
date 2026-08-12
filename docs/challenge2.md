# Challenge 2 — Project Submission Agent

Kod: [`src/exposure_browser_agent/challenge2_project_submission.py`](../src/exposure_browser_agent/challenge2_project_submission.py)

| | |
|---|---|
| **Goal** | Sayfadaki brief'i ve beş proje seçeneğini okuyup, brief'e uyan projeyi kendi reasoning'iyle seçmek, sonra `data/submission.md`'deki linklerle göndermek. |
| **Input** | `data/submission.md` — sadece GitHub URL ve Demo URL. **Doğru proje adı kasıtlı olarak yok**; hiçbir yerde (kod, prompt, .md) hard-code edilmez. |
| **Login** | Manuel. Challenge 1 ile aynı akış — aynı browser session, yeniden kullanılır. |
| **Navigation** | Beginner Track → Agent Lab → Project Submission Agent (`/beginner-track/agent-lab/project-submission`). |
| **Tools** | `navigate`, `click`, `input`, `select_dropdown`, `dropdown_options`, `find_text`, `extract`, `scroll`, `wait`, `done`. Aynı kısıtlı liste (bkz. Challenge 1). |
| **Yasaklar** | Brief'i ve tüm seçenekleri okumadan proje seçmek yok · submission.md dışında bir link yazmak yok · "Testi sıfırla" yok · portal dışına çıkmak yok. |
| **Success** | "Doğru proje ✓" mesajı find_text/extract ile doğrulanmadan görev tamamlanmış sayılmaz. |
| **Recovery** | Yanlış proje seçildiği bildirilirse, brief'i ve kalan seçenekleri tekrar okuyup farklı bir seçenekle bir kez daha dener. Hiçbir seçenek brief'e net şekilde uymuyorsa, agent durur ve nedenini raporlar — tahmin yürütmez. |
