\# Study Group Sessions API

İmtahana hazırlıq və tədris qrupu sessiyalarını idarə etmək üçün \*\*FastAPI\*\* və \*\*SQLite\*\* (`aiosqlite` və xam/parametrləşdirilmiş SQL sorğuları) ilə hazırlanmış modul REST API.

\## Həll Edilən Problem

Tələbə qruplarında imtahan hazırlığı görüşlərinin mövzusu, yeri (otaq və ya online link), vaxtı, müddəti və maksimum iştirakçı sayı adətən mesajlaşma qruplarında itir. Bu API bütün sessiyaları vahid `/sessions` resursu altında toplamağa, yoxlama qaydaları ilə səhv girişlərin qarşısını almağa, onları filtrləməyə, yeniləməyə və silməyə imkan verir.

\## Data Modeli və Yoxlama Qaydaları (`schemas.py` / `database.py`)

`id` sahəsi SQLite tərəfindən `PRIMARY KEY AUTOINCREMENT` ilə avtomatik yaradılır və müştəri tərəfindən göndərilmir. Sxem \*\*6 fərqli məlumat tipindən\*\* (`str`, `Literal`, `int`, `float`, `date`, `bool`) istifadə edir:

| Sahə | Tip | Validation qaydası | Səbəbi |

| :--- | :--- | :--- | :--- |

| `id` | `int` | `PRIMARY KEY AUTOINCREMENT` | Hər sessiyanı bənzərsiz müəyyən edir; müştəri göndərmir. |

| `subject` | `str` | 2–100 simvol (`strip` olunur) | Boş və ya həddindən uzun mövzu adlarının qarşısını alır. |

| `organizer\_name` | `str` | 2–60 simvol (`strip` olunur) | Sessiyanı yaradan şəxsi aydın göstərir. |

| `location` | `str` | 2–120 simvol (`strip` olunur) | Otaq nömrəsi və ya online platforma/link saxlanılır. |

| `mode` | `Literal` | Yalnız `"in\_person"` və ya `"online"` | Səhv yazılmış və ya qeyri-standart formatların qarşısını alır. |

| `max\_students` | `int` | `2 <= x <= 30` | 1 nəfər qrup sayılmır, 30-dan çoxu qrup formatını aşır. |

| `duration\_hours` | `float` | `0 < x <= 6` | Yarım saatlıq (`1.5`) müddətləri dəstəkləyir, real limiti qoruyur. |

| `session\_date` | `date` | `YYYY-MM-DD`, keçmiş tarix ola bilməz | Keçmişə sessiya planlanmasının qarşısını alır (`@field\_validator`). |

| `is\_active` | `bool` | Default `True` | Bitmiş və ya ləğv edilmiş sessiyanı silmədən bağlamaq üçün. |

Eyni məhdudiyyətlərin bir hissəsi SQLite cədvəlində də `CHECK(...)` şərtləri ilə dublikat qoruma kimi əlavə edilib.

\## Qovluq Strukturu

\- `main.py` — FastAPI tətbiqinin giriş nöqtəsi, `lifespan` ilə bazanın işə düşməsi, HTTP logging middleware və `/` sağlamlıq yoxlaması (health check).

\- `auth.py` — `X-Token` başlığını `secrets.compare\_digest` ilə yoxlayan autentifikasiya dependency-si.

\- `schemas.py` — `SessionBase`, `SessionCreate`, `SessionUpdate` və `SessionResponse` Pydantic modelləri.

\- `database.py` — `aiosqlite` və parametrləşdirilmiş (`?`) xam SQL sorğuları ilə CRUD əməliyyatları.

\- `routers/sessions.py` — `/sessions` endpoint-ləri (`POST`, `GET`, `GET /{id}`, `PATCH`, `DELETE`).

\- `screenshots/` — Swagger UI üzərindən çəkilmiş uğurlu CRUD (`200`/`201`) və xəta (`401`, `404`, `422`) test görüntüləri.

\## Endpoint-lər

Bütün `/sessions` endpoint-ləri `X-Token` başlığı tələb edir (`GET /` açıqdır):

| Metod | Yol | Açıqlama | Status kodları |

| :--- | :--- | :--- | :--- |

| `GET` | `/` | Serverin işlək olduğunu yoxlayır | `200` |

| `POST` | `/sessions` | Yeni tədris sessiyası yaradır | `201`, `401`, `422` |

| `GET` | `/sessions` | Sessiyaların siyahısını qaytarır (`?mode=...\&is\_active=...` filtri ilə) | `200`, `401`, `422` |

| `GET` | `/sessions/{session\_id}` | Verilmiş `id`-yə uyğun sessiyanı qaytarır | `200`, `401`, `404` |

| `PATCH` | `/sessions/{session\_id}` | Sessiyanın göndərilən sahələrini qismən yeniləyir | `200`, `400`, `401`, `404`, `422` |

| `DELETE` | `/sessions/{session\_id}` | Sessiyanı bazadan silir | `200`, `401`, `404` |

\## Quraşdırılma və İşə Salınma

1\. Virtual mühit yaradın və aktivləşdirin:

&#x20;  ```bash

&#x20;  python -m venv venv

&#x20;  # Windows:

&#x20;  venv\\Scripts\\activate

&#x20;  # macOS/Linux:

&#x20;  source venv/bin/activate

&#x20;  ```

2\. Asılılıqları quraşdırın:

&#x20;  ```bash

&#x20;  pip install -r requirements.txt

&#x20;  ```

3\. Serveri işə salın:

&#x20;  ```bash

&#x20;  uvicorn main:app --reload

&#x20;  ```

4\. Brauzerdə `http://127.0.0.1:8000/docs` ünvanını açaraq Swagger UI vasitəsilə endpoint-ləri test edin. Server ilk dəfə işə düşəndə `study\_sessions.db` bazası və `sessions` cədvəli avtomatik yaradılır.

\## Autentifikasiya

\- \*\*Header:\*\* `X-Token`

\- \*\*Susmaya görə (default) token:\*\* `secret-token-123`

\- Token dəyərini `API\_TOKEN` environment dəyişəni ilə dəyişmək mümkündür.

\- Başlıq göndərilmədikdə və ya yanlış olduqda `401 Unauthorized` qaytarılır.

\## Test Skrinşotları (`screenshots/`)

1\. `1\_post\_success.png` — `POST /sessions` (`201 Created`)

2\. `2\_get\_all\_success.png` — `GET /sessions` (`200 OK`)

3\. `3\_get\_one\_success.png` — `GET /sessions/{session\_id}` (`200 OK`)

4\. `4\_patch\_success.png` — `PATCH /sessions/{session\_id}` (`200 OK`)

5\. `5\_delete\_success.png` — `DELETE /sessions/{session\_id}` (`200 OK`)

6\. `6\_error\_401.png` — Yanlış `X-Token` (`401 Unauthorized`)

7\. `7\_error\_404.png` — Mövcud olmayan `id` (`404 Not Found`)

8\. `8\_error\_422.png` — Keçmiş tarix və limitdən kənar `max\_students` (`422 Unprocessable Entity`)

\## AI Alətlərindən İstifadə Haqqında Qeyd

Bu layihədə AI alətlərindən domen sxeminin qurulması, FastAPI modul strukturu (`lifespan`, logging middleware, `Depends` ilə token yoxlanışı), `aiosqlite` parametrləşdirilmiş sorğuları, `Header(default=None)` davranışı və terminal/sənədləşmə məsələlərində kömək və öyrənmə məqsədilə istifadə edilmişdir. Bütün fayllar nəzərdən keçirilmiş, lokal mühitdə Swagger UI üzərindən test edilmiş və skrinşotlarla təsdiqlənmişdir.

\## Qısa Texniki İzahlar

\- \*\*Niyə `Depends(verify\_token)` istifadə olunub?\*\* Autentifikasiya məntiqini bir dəfə yazıb bütün `/sessions` router-inə tətbiq edir, `GET /` sağlamlıq yoxlamasını açıq saxlayır və Swagger UI (`/docs`) səhifəsində `X-Token` başlığını avtomatik göstərir.

\- \*\*Niyə `Header(default=None, alias="X-Token")` yazılıb?\*\* Başlıq ümumiyyətlə göndərilməyəndə FastAPI-nin `422` yox, məhz `401 Unauthorized` qaytarması üçün.

\- \*\*SQL injection-dan necə qorunur?\*\* Bütün dəyərlər `?` yer tutucuları ilə ötürülür; `PATCH` sorğusunda dinamik qurulan sütun adları isə `ALLOWED\_UPDATE\_FIELDS` siyahısından süzülür.

\- \*\*Niyə `SessionCreate`, `SessionUpdate` və `SessionResponse` ayrıdır?\*\* `SessionCreate` zamanı `id` göndərilməməlidir, `SessionUpdate` zamanı sahələr istəyə bağlıdır (qismən yeniləmə), `SessionResponse` isə bazanın yaratdığı `id` sahəsini də cavaba daxil edir.

\- \*\*Sorğu axını (`POST /sessions`):\*\* `main.py` (logging middleware başlanğıc vaxtı) → `routers/sessions.py` → `auth.py` (`verify\_token`) → `schemas.py` (`SessionCreate` validation) → `database.py` (`INSERT` + `SELECT`) → `SessionResponse` (`201`) → `main.py` (status və icra müddətinin logu).