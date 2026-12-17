# Эксплуатация FraudGuard 0.0.7

Документ предназначен для человека, который запускает и обслуживает систему. Все команды выполняются из корня репозитория, если не указано иное.

## 1. Развёртывание

Требуются Docker Engine, Docker Compose и свободные порты `8080` и `3000`.

```bash
git clone -b lab7 https://gitverse.ru/lleninnn/mispisit-lab1
cd mispisit-lab1
docker compose up -d
docker compose ps
docker compose logs --tail=100 app
```

Compose скачивает опубликованный образ `lleninnn/mispisit-lab1:0.0.7`; локальная сборка не требуется. После healthcheck PostgreSQL приложение автоматически применяет миграции.

Адреса:

- FraudGuard: http://localhost:8080
- Grafana: http://localhost:3000
- Grafana: логин `app`, пароль `app`.

Сервисы `app`, `db` и `dashboard` работают постоянно. Сервисы `backup` и `restore` имеют профиль `tools` и запускаются только вручную.

## 2. Обновление версии

Перед обновлением создайте и проверьте резервную копию по разделу 3. Не выполняйте `docker compose down -v`: флаг `-v` удалит данные.

```bash
git fetch origin
git switch lab7
git pull origin lab7
docker compose up -d
docker compose logs --tail=100 app
```

Приложение само выполнит миграции. После обновления проверьте прежние записи, новую функцию и версию `0.0.7`, затем пройдите `docs/testing.md`.

## 3. Резервная копия

Создаётся логическая, горячая и полная копия PostgreSQL. База продолжает работать во время копирования.

```bash
docker compose run --rm backup
```

Результат: `backup/app.sql`. Каталог `backup/` нельзя добавлять в Git.

Проверка в Linux или macOS:

```bash
test -s backup/app.sql
grep -n "django_migrations" backup/app.sql
```

Проверка в Windows PowerShell:

```powershell
Get-Item .\backup\app.sql
Select-String -Path .\backup\app.sql -Pattern "django_migrations"
```

Копия считается пригодной для контрольного восстановления, если файл существует, имеет ненулевой размер и содержит таблицу `django_migrations`.

## 4. Контрольное восстановление

**Внимание:** команда `docker compose down -v` удаляет том базы. Выполняйте сценарий только после успешной проверки `backup/app.sql` и только на учебном стенде.

```bash
docker compose down -v
docker compose up -d db
docker compose run --rm restore
docker compose up -d
docker compose exec app python app.py showmigrations fraudguard
```

Ожидаемый результат:

- прежние транзакции и уведомления восстановлены с прежними ID;
- статусы транзакций и прочтения уведомлений сохранены;
- обе миграции отмечены `[X]` и не применяются повторно;
- записи, созданные после резервной копии, отсутствуют.

## 5. Откат неудачного обновления

Если проблема возникла только в приложении `0.0.7`, верните в `docker-compose.yml` прежний образ:

```yaml
image: lleninnn/mispisit-lab1:0.0.6
```

Затем выполните:

```bash
docker compose pull app
docker compose up -d app
docker compose logs --tail=100 app
```

Схему базы откатывать не требуется: версия `0.0.7` не добавляет миграций. Если повреждены данные, восстановите базу из копии, созданной до обновления. Опубликованные теги прежних версий не перезаписываются.

## 6. План восстановления после сбоя

Указанные сроки относятся к небольшой учебной базе и являются ориентировочными. RPO при ручном копировании — интервал между последней успешной копией и сбоем.

| Сбой | Как заметить | Что делать | Время | Возможная потеря данных |
|---|---|---|---:|---|
| Приложение не отвечает | Страница `:8080` недоступна; `docker compose ps` показывает остановку или перезапуск `app` | Выполнить `docker compose logs --tail=100 app`, затем `docker compose up -d app`. Проверить главную и сценарий testing | До 5 минут | Нет |
| Повреждена база | `db` не проходит healthcheck; ошибки PostgreSQL и Django ORM | Проверить `docker compose logs --tail=100 db`. После подтверждения наличия копии выполнить восстановление из раздела 4 | 15–30 минут | С момента последней копии |
| Неудачное обновление | После `up -d` интерфейс недоступен или прежние функции не работают | Вернуть тег `0.0.6` по разделу 5. При повреждении данных дополнительно восстановить копию | Около 10 минут | Нет при откате только кода; иначе с момента последней копии |
| Потерян сервер | Недоступны приложение, база и локальные файлы сервера | На новом Docker-хосте развернуть `lab7`, поместить внешнюю копию в `backup/app.sql`, запустить `db`, затем `restore` и остальные сервисы | 30–60 минут | С момента последней внешней копии |

Локальная копия на том же сервере не защищает от его потери. Для реальной эксплуатации её необходимо дополнительно хранить отдельно; внешнее хранилище в версии `0.0.7` не реализовано.

## 7. Диагностика и остановка

```bash
docker compose ps
docker compose logs --tail=100 app
docker compose logs --tail=100 db
docker compose logs --tail=100 dashboard
docker compose exec app python app.py showmigrations fraudguard
docker compose exec app python app.py makemigrations --check --dry-run
```

Обычная остановка без удаления данных:

```bash
docker compose down
```

Повторный запуск:

```bash
docker compose up -d
```

После любого восстановления или обновления пройдите `docs/testing.md`.