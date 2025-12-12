```bash
Запуск: docker-compose up -d --build

Проверка статуса: docker-compose ps

Сервисы доступны по адресам:

Gateway API: http://localhost:8000
File Service: http://localhost:8001
Analysis Service: http://localhost:8002

Открыть интерфейс Gateway API: http://localhost:8000/docs

Отправить файл через endpoint: POST /submit?student_id={id}&assignment_id={id}

Проверить результат анализа: GET /report/{file_id}

Пример запроса: curl http://localhost:8000/report/1

Остановка сервисов: docker-compose down