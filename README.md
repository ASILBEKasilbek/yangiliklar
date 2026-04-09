# Stratix — Yangiliklar API

Django REST Framework asosida qurilgan Yangiliklar API. JWT autentifikatsiya, Swagger dokumentatsiya, admin panel va to'liq CRUD operatsiyalari mavjud.

---

## Texnologiyalar

| Texnologiya | Versiya |
|---|---|
| Python | 3.14 |
| Django | 6.0 |
| Django REST Framework | 3.17 |
| drf-spectacular (Swagger) | 0.29 |
| Simple JWT | 5.5 |
| django-filter | 25.2 |
| Pillow | 12.2 |

---

## O'rnatish

```bash
git clone <repo-url>
cd stratix

python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Brauzerda: http://127.0.0.1:8000 → avtomatik Swagger ga yo'naltiriladi.

---

## Autentifikatsiya

API **JWT Bearer token** ishlatadi. Faqat admin endpointlari uchun token kerak. Public endpointlar tokensiz ishlaydi.

### Token olish

```http
POST /api/auth/token/
Content-Type: application/json

{
  "username": "admin",
  "password": "Admin1234!"
}
```

**Javob:**
```json
{
  "access": "eyJhbGci...",
  "refresh": "eyJhbGci..."
}
```

> **Muhim:** Faqat `access` tokenni ishlating. `refresh` token boshqa maqsad uchun.

### Token yangilash

`access` token 6 soatdan keyin eskiradi. `refresh` token (7 kun) bilan yangilang:

```http
POST /api/auth/token/refresh/
Content-Type: application/json

{
  "refresh": "eyJhbGci..."
}
```

### Swagger da token ishlatish

1. `POST /api/auth/token/` ga username/password yuboring
2. Javobdagi `access` qiymatini ko'chiring
3. Swagger sahifasidagi **Authorize** tugmasini bosing
4. `Bearer eyJhbGci...` ko'rinishida kiriting

---

## Swagger / Dokumentatsiya

| URL | Tavsif |
|---|---|
| `/api/docs/` | Swagger UI (interaktiv) |
| `/api/redoc/` | ReDoc (o'qish uchun) |
| `/api/schema/` | OpenAPI JSON schema |

---

## Public API Endpointlari

Token talab qilinmaydi. Faqat `published` holattagi maqolalar qaytariladi.

---

### 1. Yangiliklar ro'yxati

```http
GET /articles/
```

**Query parametrlar:**

| Parametr | Tur | Tavsif |
|---|---|---|
| `search` | string | Sarlavha, qisqa mazmun yoki kontent bo'yicha qidiruv |
| `is_featured` | boolean | `true` — faqat tanlangan yangiliklar |
| `is_breaking` | boolean | `true` — faqat muhim yangiliklar |
| `category` | string | Kategoriya slug'i (masalan: `texnologiya`) |
| `tag` | string | Teg slug'i (masalan: `django`) |
| `published_after` | datetime | Shu vaqtdan keyin nashr etilganlar |
| `published_before` | datetime | Shu vaqtgacha nashr etilganlar |
| `ordering` | string | `-published_at` \| `views_count` \| `-views_count` |
| `page` | integer | Sahifa raqami (standart: 1) |
| `page_size` | integer | Sahifadagi yozuvlar (standart: 10, max: 50) |

**Javob `200`:**
```json
{
  "status": "success",
  "pagination": {
    "total": 25,
    "page": 1,
    "page_size": 10,
    "total_pages": 3,
    "has_next": true,
    "has_previous": false,
    "next": "http://127.0.0.1:8000/articles/?page=2",
    "previous": null
  },
  "results": [
    {
      "id": "7c1de4e2-aac7-4768-a7c7-a15fb9dc4eee",
      "title": "Django 6.0 chiqdi",
      "slug": "django-60-chiqdi",
      "summary": "Django 6.0 rasman chiqarildi.",
      "cover_image": null,
      "category": {
        "id": 1,
        "name": "Texnologiya",
        "slug": "texnologiya",
        "description": "IT yangiliklari",
        "articles_count": 5
      },
      "tags": [{"id": 1, "name": "Django", "slug": "django"}],
      "status": "published",
      "is_featured": true,
      "is_breaking": false,
      "views_count": 42,
      "published_at": "2026-04-09T23:29:30+05:00",
      "created_at": "2026-04-09T23:29:30+05:00"
    }
  ]
}
```

---

### 2. Bitta yangilik tafsilotlari

```http
GET /articles/{slug}/
```

Slug — maqolaning URL-do'stona identifikatori (masalan: `django-60-chiqdi`). Har bir so'rovda `views_count` 1 ga oshadi.

**Javob `200`:**
```json
{
  "status": "success",
  "data": {
    "id": "7c1de4e2-aac7-4768-a7c7-a15fb9dc4eee",
    "title": "Django 6.0 chiqdi",
    "slug": "django-60-chiqdi",
    "summary": "Qisqa mazmun",
    "content": "To'liq matn...",
    "cover_image": "http://127.0.0.1:8000/media/news/covers/2026/04/img.jpg",
    "category": { "id": 1, "name": "Texnologiya", "slug": "texnologiya", "description": "...", "articles_count": 5 },
    "tags": [],
    "status": "published",
    "is_featured": true,
    "is_breaking": false,
    "views_count": 43,
    "published_at": "2026-04-09T23:29:30+05:00",
    "created_at": "2026-04-09T23:29:30+05:00",
    "updated_at": "2026-04-10T10:00:00+05:00",
    "related_articles": [...]
  }
}
```

**Javob `404`:**
```json
{
  "status": "error",
  "code": 404,
  "errors": { "detail": "No Article matches the given query." }
}
```

---

### 3. Tanlangan (featured) yangiliklar

```http
GET /articles/featured/
```

`is_featured=true` bo'lgan nashr etilgan yangiliklar. Sahifalash mavjud. Javob formati `/articles/` bilan bir xil.

---

### 4. Muhim (breaking) yangiliklar

```http
GET /articles/breaking/
```

`is_breaking=true` bo'lgan so'nggi **5 ta** yangilik. Sahifalash yo'q.

**Javob `200`:**
```json
{
  "status": "success",
  "results": [
    { "id": "...", "title": "...", "slug": "...", ... }
  ]
}
```

---

## Admin API Endpointlari

Barcha admin endpointlari uchun **`Authorization: Bearer <access_token>`** sarlavhasi majburiy.

Faqat `is_staff=true` yoki `is_superuser=true` foydalanuvchilar kira oladi.

---

### 5. Kategoriyalar ro'yxati

```http
GET /api/admin/categories/
Authorization: Bearer <token>
```

Maqola yaratish/tahrirlashda kategoriya dropdown'ini to'ldirish uchun.

**Javob `200`:**
```json
[
  {
    "id": 1,
    "name": "Texnologiya",
    "slug": "texnologiya",
    "description": "IT va texnologiya yangiliklari",
    "articles_count": 5
  }
]
```

---

### 6. Admin — Barcha maqolalar ro'yxati

```http
GET /api/admin/articles/
Authorization: Bearer <token>
```

`draft`, `published`, `archived` — barchasi ko'rinadi.

**Query parametrlar:**

| Parametr | Tur | Tavsif |
|---|---|---|
| `status` | string | `draft` \| `published` \| `archived` |
| `search` | string | Qidiruv |
| `category` | string | Kategoriya slug'i |
| `tag` | string | Teg slug'i |
| `is_featured` | boolean | Featured filtri |
| `is_breaking` | boolean | Breaking filtri |
| `ordering` | string | `-created_at` \| `views_count` |
| `page` | integer | Sahifa raqami |
| `page_size` | integer | Hajm (max 50) |

Javob formati public `/articles/` bilan bir xil (pagination + results).

---

### 7. Admin — Yangi maqola yaratish

```http
POST /api/admin/articles/
Authorization: Bearer <token>
Content-Type: application/json
```

**So'rov tanasi:**
```json
{
  "title": "Yangilik sarlavhasi",
  "summary": "Qisqa tavsif (max 500 belgi)",
  "content": "To'liq matn...",
  "category": 1,
  "tags": [1, 2],
  "status": "draft",
  "is_featured": false,
  "is_breaking": false
}
```

> Rasm yuklash uchun `Content-Type: multipart/form-data` va `cover_image` field'ini qo'shing.

**Maydonlar:**

| Maydon | Majburiy | Tavsif |
|---|---|---|
| `title` | ✅ | Sarlavha (max 300 belgi) |
| `summary` | ✅ | Qisqa mazmun (max 500 belgi) |
| `content` | ✅ | To'liq matn |
| `category` | ✅ | Kategoriya ID |
| `tags` | ❌ | Teglar ID massivi |
| `status` | ❌ | `draft` (standart) \| `published` \| `archived` |
| `is_featured` | ❌ | Tanlangan (standart: `false`) |
| `is_breaking` | ❌ | Muhim (standart: `false`) |
| `cover_image` | ❌ | Rasm fayli (multipart) |

**Javob `201`:**
```json
{
  "status": "success",
  "message": "Yangilik muvaffaqiyatli yaratildi.",
  "data": { ...to'liq maqola... }
}
```

---

### 8. Admin — Maqolani ko'rish

```http
GET /api/admin/articles/{slug}/
Authorization: Bearer <token>
```

Har qanday statusdagi (draft/published/archived) maqolani ko'rish.

**Javob `200`:**
```json
{
  "status": "success",
  "data": { ...to'liq maqola... }
}
```

---

### 9. Admin — Maqolani to'liq yangilash (PUT)

```http
PUT /api/admin/articles/{slug}/
Authorization: Bearer <token>
Content-Type: application/json
```

**Barcha majburiy maydonlarni qayta yuboring.** Yuborilmagan maydonlar bo'sh qoladi.

```json
{
  "title": "Yangilangan sarlavha",
  "summary": "Yangilangan tavsif",
  "content": "Yangilangan matn...",
  "category": 1,
  "status": "published"
}
```

---

### 10. Admin — Maqolani qisman yangilash (PATCH)

```http
PATCH /api/admin/articles/{slug}/
Authorization: Bearer <token>
Content-Type: application/json
```

Faqat o'zgartirmoqchi bo'lgan maydonlarni yuboring:

```json
{ "status": "published" }
```

```json
{ "is_featured": true, "is_breaking": true }
```

**Javob `200`:**
```json
{
  "status": "success",
  "message": "Yangilik muvaffaqiyatli yangilandi.",
  "data": { ...yangilangan maqola... }
}
```

---

### 11. Admin — Maqolani o'chirish

```http
DELETE /api/admin/articles/{slug}/
Authorization: Bearer <token>
```

Maqolani bazadan butunlay o'chiradi. Bu amalni qaytarib bo'lmaydi.

**Javob `200`:**
```json
{
  "status": "success",
  "message": "\"Django 6.0 chiqdi\" yangiligi ochirildi."
}
```

---

## Xato javoblari

Barcha xatolar quyidagi formatda qaytariladi:

```json
{
  "status": "error",
  "code": 401,
  "errors": {
    "detail": "Authentication credentials were not provided."
  }
}
```

| Kod | Sabab |
|---|---|
| `400` | Validatsiya xatosi (noto'g'ri ma'lumot) |
| `401` | Token yo'q yoki noto'g'ri |
| `403` | Admin huquqi yo'q |
| `404` | Maqola topilmadi |

---

## Ma'lumot modellari

### Article (Maqola)

| Maydon | Tur | Tavsif |
|---|---|---|
| `id` | UUID | Avtomatik yaratiladi |
| `title` | string | Sarlavha |
| `slug` | string | URL identifikator (avtomatik) |
| `summary` | string | Qisqa mazmun |
| `content` | text | To'liq matn |
| `cover_image` | image | Muqova rasmi |
| `category` | FK | Kategoriya |
| `tags` | M2M | Teglar |
| `status` | enum | `draft` / `published` / `archived` |
| `is_featured` | bool | Tanlangan yangilik |
| `is_breaking` | bool | Muhim yangilik |
| `views_count` | int | Ko'rishlar soni |
| `published_at` | datetime | Nashr vaqti |
| `created_at` | datetime | Yaratilgan vaqt |
| `updated_at` | datetime | Oxirgi tahrir vaqti |

### Status logikasi

- `draft` → Faqat admin APIda ko'rinadi
- `published` → Public va admin APIda ko'rinadi. Nashr vaqti avtomatik o'rnatiladi
- `archived` → Faqat admin APIda ko'rinadi

---

## Django Admin Panel

```
http://127.0.0.1:8000/admin/
```

| Login | Parol |
|---|---|
| `admin` | `Admin1234!` |

Admin paneldan kategoriya, teg va maqolalarni to'g'ridan-to'g'ri boshqarish mumkin.
