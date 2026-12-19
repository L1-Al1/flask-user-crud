# Flask User CRUD API

Python **Flask** və **Flask-SQLAlchemy (SQLite)** əsasında hazırlanmış standart RESTful istifadəçi idarəetməsi (User CRUD) API layihəsi.

## Layihə Strukturu

```text
flask-user-crud/
├── app.py                    # Əsas Flask tətbiqi, SQLAlchemy modeli və CRUD marşrutları
├── requirements.txt          # Layihə asılılıqları
├── .gitignore                # Git-ə düşməməli fayllar və qovluqlar
├── postman_collection.json   # Postman v2.1 test kolleksiyası
├── tests/
│   └── test_app.py           # Avtomatlaşdırılmış pytest testləri
└── README.md
```

## Quraşdırma və İşə Salma

1. Repozitoriyanı klonlayın və qovluğa keçin:
   ```powershell
   git clone https://github.com/L1-Al1/flask-user-crud.git
   cd flask-user-crud
   ```

2. Virtual mühit yaradın və aktivləşdirin:
   ```powershell
   py -3 -m venv venv
   .\venv\Scripts\activate
   ```

3. Asılılıqları quraşdırın:
   ```powershell
   pip install -r requirements.txt
   ```

4. Tətbiqi işə salın:
   ```powershell
   python app.py
   ```
   Server standart olaraq `http://127.0.0.1:5000` ünvanında işləyəcək.

## API Endpoint Spesifikasiyası

| HTTP Metodu | Endpoint | Təsvir | Status Kodları |
| :--- | :--- | :--- | :--- |
| `POST` | `/users` | Yeni istifadəçi yaradır | `201 Created`, `400 Bad Request`, `409 Conflict` |
| `GET` | `/users` | Bütün istifadəçilərin siyahısını qaytarır | `200 OK` |
| `GET` | `/users/<id>` | ID-yə görə tək istifadəçini qaytarır | `200 OK`, `404 Not Found` |
| `PUT` | `/users/<id>` | Mövcud istifadəçini yeniləyir | `200 OK`, `400 Bad Request`, `404 Not Found`, `409 Conflict` |
| `DELETE` | `/users/<id>` | İstifadəçini silir | `200 OK`, `404 Not Found` |

### Nümunə JSON Sorğu (`POST /users` və `PUT /users/<id>`)

```json
{
  "name": "Ali Huseynli",
  "email": "ali@example.com",
  "age": 20,
  "role": "student"
}
```

### Nümunə Uğurlu Cavab (`201 Created`)

```json
{
  "id": 1,
  "name": "Ali Huseynli",
  "email": "ali@example.com",
  "age": 20,
  "role": "student"
}
```

### Nümunə Xəta Cavabı (`400 Bad Request` / `404 Not Found`)

```json
{
  "error": "Name and email are required"
}
```

```json
{
  "error": "User not found"
}
```

## Avtomatik Testlər və Postman

`pytest` ilə bütün endpoint və xəta ssenarilərini yoxlayın:

```powershell
.\venv\Scripts\pytest.exe -v
```

Postman-da test etmək üçün `postman_collection.json` faylını **Import** edin və server açıq olduqda sorğuları ardıcıllıqla göndərin.
