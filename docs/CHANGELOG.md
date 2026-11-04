# CHANGELOG.md

> История принятых изменений проекта и правил их фиксации.
>
> Версия документа: **1.0**  
> Дата создания: **2026-07-24**  
> Порядок записей: **новые записи сверху**

---

## 0. Назначение changelog

`CHANGELOG.md` отвечает только на вопрос:

> **Что в проекте изменилось, почему это было принято и на что повлияло?**

Он не является:

- текущим описанием проекта — актуальные решения находятся в `PROJECT.md`;
- спецификацией интерфейсов — актуальные контракты находятся в `CONTRACTS.md`;
- списком текущих задач — статусы находятся в `ROADMAP.md`;
- копией Git history;
- протоколом всей переписки с ИИ;
- хранилищем отвергнутых идей и черновых вариантов.

`CHANGELOG.md` помогает человеку или ИИ-агенту понять, **почему текущее решение отличается от прежнего**, не перечитывая старые чаты и архивные документы.

---

## 1. Когда запись обязательна

Запись добавляется, если принято хотя бы одно из изменений:

- изменено назначение или границы проекта;
- изменена архитектура или ответственность модулей;
- изменены governance, полномочия документов или постоянный workflow агента;
- изменён неизменяемый инвариант;
- выбран или заменён элемент технологического стека;
- добавлена или удалена существенная зависимость;
- изменён внешний или внутренний контракт;
- изменена версия JSON/YAML-схемы;
- добавлен, удалён или переименован статус, enum или поле;
- изменена модель риск-оценки, полноты или critical override;
- изменена политика безопасности, хранения или очистки;
- изменена граница MVP;
- принято решение по ранее `OPEN`-вопросу;
- отложенная функция перенесена в MVP или наоборот;
- завершён значимый релиз или этап, меняющий доступные возможности;
- исправлена ошибка, которая меняла смысл результата или безопасность.

---

## 2. Когда запись не нужна

Changelog обычно не обновляется при:

- исправлении опечатки;
- форматировании Markdown;
- переименовании локальной переменной без изменения поведения;
- добавлении обычного unit-теста к уже зафиксированному поведению;
- рефакторинге без изменения контракта и архитектуры;
- обновлении чекбокса текущей задачи — это делает `ROADMAP.md`;
- промежуточном коммите;
- обсуждении идеи, которая ещё не принята;
- временной локальной отладке;
- изменении комментария в коде без смыслового изменения.

Если изменение не влияет на будущего разработчика, пользователя, контракт, безопасность или способ эксплуатации, записи, скорее всего, не требуется.

---

## 3. Главный порядок обновления документов

При принятом изменении документы обновляются в следующем порядке:

1. определить владельца актуальной информации;
2. изменить документ владельца области по карте `PROJECT.md` §0.2;
3. обновить задачи/статус в `ROADMAP.md`, если изменение влияет на план;
4. добавить запись в `CHANGELOG.md`;
5. проверить отсутствие противоречий между документами;
6. изменить код и тесты либо, если изменение возникло из реализации, убедиться, что код и документация уже синхронизированы.

`CHANGELOG.md` никогда не должен быть единственным местом, где записано актуальное решение.

Пример:

- в changelog написано, что выбран асинхронный API;
- в `CONTRACTS.md` должны быть обновлены маршруты и статус решения;
- в `ROADMAP.md` должен быть снят соответствующий блокер.

---

## 4. Формат разделов

### 4.1. Верхний раздел `Unreleased`

Все принятые, но ещё не вошедшие в оформленный релиз изменения сначала записываются в раздел:

```markdown
## [Unreleased]
```

При выпуске версии записи переносятся под заголовок версии:

```markdown
## [0.1.0] — 2026-08-15
```

До появления программного релиза допускаются только датированные проектные записи.

### 4.2. Категории

Используются категории:

- **Added** — добавлена новая возможность, документ или контракт;
- **Changed** — изменено существующее решение или поведение;
- **Fixed** — исправлена ошибка в поведении, контракте или безопасности;
- **Removed** — удалена возможность, зависимость или контракт;
- **Deprecated** — решение пока работает, но будет удалено;
- **Security** — изменение, связанное с безопасностью;
- **Decision** — принято важное проектное решение по открытому вопросу.

Необязательно использовать все категории в каждой записи.

### 4.3. Содержание пункта

Хороший пункт отвечает минимум на три вопроса:

1. что изменено;
2. почему;
3. какое последствие для проекта.

Рекомендуемый формат:

```markdown
- **[Область] Краткое изменение.** Причина: ... Влияние: ...
```

Для крупного решения допускается расширенный формат:

```markdown
### Decision

- **[API] Выбран асинхронный job-style профиль.**
  - Причина: анализ видео может превышать безопасное время одного HTTP-запроса.
  - Влияние: добавляются операции создания задачи, получения статуса и результата.
  - Обновлены: `CONTRACTS.md`, `ROADMAP.md`.
  - Миграция: синхронный маршрут не реализуется в MVP.
```

---

## 5. Правила качества записи

### 5.1. Запись должна быть конкретной

Плохо:

```markdown
- Улучшена архитектура.
```

Хорошо:

```markdown
- **[Storage] Запись результата вынесена за интерфейс ResultRepository.** Причина: возможность позднее заменить JSON-файлы на SQLite без изменения модулей анализа.
```

### 5.2. Записывается принятое решение, а не процесс размышлений

Плохо:

```markdown
- Думали использовать Redis, потом Celery, потом решили пока посмотреть.
```

Хорошо:

```markdown
- **[Queue] Внешний брокер исключён из MVP.** Причина: локальному прототипу достаточно внутренней очереди, а Redis/Celery преждевременно усложняют установку.
```

### 5.3. Не дублировать весь актуальный текст

Плохо: вставлять полную JSON Schema в changelog.

Хорошо:

```markdown
- **[Schema] В AnalysisResult добавлен блок completeness.** Подробная структура зафиксирована в `CONTRACTS.md`, schema version повышена до 1.1.
```

### 5.4. Не переписывать историю задним числом

Если старая запись оказалась ошибочной:

- не удалять её молча;
- добавить новую запись, отменяющую или уточняющую решение;
- при очевидной опечатке допускается исправление без отдельного пункта.

### 5.5. Использовать абсолютные даты

Используется формат:

```text
YYYY-MM-DD
```

Не использовать «сегодня», «вчера», «на прошлой неделе».

### 5.6. Не записывать секреты и внутренние данные

Запрещено включать:

- токены;
- пароли;
- реальные пути пользователей;
- содержимое анализируемых файлов;
- персональные данные;
- внутренние детали инцидента, не нужные проектной истории.

---

## 6. Версионирование проекта

До первого работающего прототипа рекомендуется использовать:

```text
0.x.y
```

Пример:

- `0.1.0` — первый сквозной каркас;
- `0.2.0` — базовые реальные анализаторы;
- `0.3.0` — WebUI/API и результат;
- `1.0.0` — согласованный стабильный MVP, если критерии действительно выполнены.

Правила SemVer:

- `MAJOR` — несовместимое изменение публичного контракта;
- `MINOR` — новая обратно совместимая возможность;
- `PATCH` — обратно совместимое исправление.

Версия программного продукта и `schema_version` JSON связаны, но не обязаны совпадать.

---

## 7. Инструкция для ИИ-агента

После выполнения задачи агент должен проверить:

1. изменилось ли принятое поведение;
2. изменился ли контракт;
3. изменился ли стек или зависимость;
4. изменилась ли безопасность или хранение;
5. разрешён ли `OPEN`-вопрос;
6. изменена ли граница MVP.

Если ответ «да» хотя бы по одному пункту:

- обновить актуальный документ владельца области;
- добавить changelog-запись;
- назвать затронутую область;
- указать причину и влияние;
- при контрактном изменении указать версию схемы;
- при миграции указать необходимые действия.

Если изменён только статус выполнения:

- обновить `ROADMAP.md`;
- changelog не нужен, если это не релиз или значимая поставка возможности.

---

## 8. Шаблон новой записи

Скопировать и заполнить:

```markdown
## [Unreleased]

### Added

- **[Область] Что добавлено.** Причина: ... Влияние: ...

### Changed

- **[Область] Что изменено.** Причина: ... Влияние: ...

### Fixed

- **[Область] Что исправлено.** Причина: ... Влияние: ...

### Removed

- **[Область] Что удалено.** Причина: ... Влияние: ...

### Security

- **[Область] Какое безопасностное изменение принято.** Риск: ... Мера: ...

### Decision

- **[Область] Какое решение принято.**
  - Причина: ...
  - Влияние: ...
  - Обновлены: `...`.
  - Миграция: не требуется / описание действий.
```

Пустые категории удаляются.

---

## 9. Контрольный пример

### Плохая запись

```markdown
- Добавили API и немного поменяли файлы.
```

Недостатки:

- непонятно, какой API;
- нет причины;
- нет влияния;
- неясно, принят ли контракт;
- невозможно понять миграцию.

### Хорошая запись

```markdown
- **[API] Добавлен асинхронный маршрут создания анализа `POST /api/v1/analyses`.** Причина: видеообработка может быть дольше времени безопасного HTTP-ожидания. Влияние: клиент получает `analysis_id` и запрашивает статус отдельно; обновлены `CONTRACTS.md` и контрактные тесты.
```

---

# История изменений

## [Unreleased]

### 2026-11-02

- **[Fixed / M8-R2H] Подготовлена инженерная ремедиация JPEG capability budget.**
  Предел native coefficients не повышается; превышение этого отдельного бюджета
  больше не останавливает безопасную обычную image обработку. Недоступность DQ
  явная, без вымышленных измерений; глобальные safety failures сохраняются.
- **[Changed / M8-R2H] Dense-video версии 1.1.0 используют versioned bounded
  sampling и сообщают фактическую temporal поддержку.** Максимум кадров/памяти
  прежний; native schema и scoring formulas/weights/thresholds не меняются.
  Старые результаты читаются, новые annotations используют raw_metrics.
  Это patch для независимого OWNER review, не OWNER acceptance или научная
  валидация. M8-R2G не пересчитывается; следующий real-corpus run не выполняется.

### 2026-10-24

- **[STATUS] Закрыт Stage 12 Macro 7 по решению OWNER в M7-R3:**
  DONE / OWNER ACCEPTED / CLOSED. M7-R1 — DESIGN ACCEPTED,
  M7-R2 — ENGINEERING ACCEPTED; implementation PR #80 — MERGED,
  merge SHA `04835a67992ec499c4151b6d733adb472ad2a45d`.
  Все пять исходных failures M7-R2 закрыты в C1. Принятые владельцем результаты
  M7-R2/C1: 3454 passed / 18 skipped, coverage 91%, полный quality barrier — PASS;
  sdist provenance, wheel-from-sdist и isolated installed smoke — PASS.
  Ручная браузерная приёмка — 6/6 PASS по сообщению OWNER.
  Это свидетельства принятой реализации, не вновь выполненные проверки M7-R3.
  Новая strict certification для указанного merge SHA не выполнялась.
  UX01–UX13 реализованы; UX14/UX15 и media preview остаются DEFERRED.
  RU/EN локализует интерфейс, сохранённые аналитические пояснения и сообщения
  остаются исходным текстом. API и семантика assessment сохранены.
  Stage 12 остаётся IN_PROGRESS; Macros 4–5 — DEFERRED, Macros 8–10 — NOT_STARTED.
  Следующий поток — Macro 8: Real Corpus & Hands-on Product Acceptance;
  приёмка корпуса и статистическая валидация этой записью не заявляются.
  Эта запись фиксирует последующую приёмку; прежние записи прогресса ниже
  и исторические failed результаты не переписаны.
- **[STATUS] Принят Macro 6:** по подтверждению владельца в M7-R2 —
  DONE / OWNER ACCEPTED / MERGED, PR #79, SHA
  `3d1ef2c0a050fdfa54e782f9c2493160a6d4f7cf`. Эта запись уточняет текущий
  статус приёмки после исторических записей ниже; прежние результаты и hashes
  не переписываются. M7-R1 — DESIGN ACCEPTED; M7-R2 — IMPLEMENTATION IN PROGRESS
  до независимых review и merge. Stage 12 остаётся IN_PROGRESS; Macros 4–5
  отложены, Macros 8–10 не завершены.
- **[WEBUI] Реализуется принятый presentation scope M7-R2:** общий Jinja shell,
  RU/EN на стабильных ключах, человекочитаемые статусы, сводка риска и выполнения
  плана с постоянными F01/F03, исходные рекомендации и сообщения, точные
  названия/версии проверок, текстовая локализация признаков и раскрываемые
  технические сведения. Stateless выбор языка и пауза обновления закреплены
  в CONTRACTS §18; границы перевода и представления — PROJECT §6.1.
  API, схемы, scoring, рекомендационная матрица, анализаторы, lifecycle и
  ограничения безопасности не меняются. Приёмка Macro 7 и новая strict
  certification не заявляются.

### 2026-10-23

- **[RESULT/WEBUI] Подготовлена адресная семантическая ремедиация M6-R2**
  (окончательная приёмка OWNER ожидается): complete+LOW уточняет, что отсутствие
  рекомендуемых действий относится только к выполненным проверкам и не
  подтверждает подлинность или безопасность. Рядом со сводкой WebUI объяснена
  граница технической полноты и достаточности свидетельств. Действия семи ветвей,
  полнота, scoring, нормализация и AASIST-L non-scoring семантика не меняются.
  Остаточная межсемейная зависимость остаётся принятым научным ограничением.
  После первоначального отказа historical full-source SHA guard владелец отдельно
  разрешил точную обратную проекцию только блока F01; она реализована с прежним
  полным историческим SHA и отдельным compatibility identity. Прежние исходники
  и остальные negative guards сохранены; VRC2 сохраняет тот же закрытый каталог.
  Исторические результаты и hashes не переписаны. Повторные проверки завершены
  2026-10-24: focused и полный quality barrier PASS; ремедиация готова к независимой
  приёмке OWNER. Macro 6 не объявлен принятым агентом.
- **[STATUS] Сверены текущие статусы по подтверждению владельца в M6-R2**:
  PR #78 — OWNER ACCEPTED / MERGED, SHA
  `35ae4d3ca11bfe0bfcfb98954bc43c911e524800`; незавершённые исследования Macro 4
  отложены, Macro 5 не начат и отложен ради завершения ВКР. Независимый инженерный
  аудит Macro 6 — PASS; финальная приёмка ремедиации ещё требуется. Macro 7
  планируется следующим, Macros 8–10 не завершены, Stage 12 остаётся IN_PROGRESS.
  Последующая приёмка PR #78 уточняет текущий статус двух записей ниже;
  исторические failed barriers и прежние SHA сохранены. Новая strict certification
  не заявляется.

- **[QUALITY] Версионирована точная совместимость исторических исследовательских проверок**
  (`STAGE13-ML-AASIST-L-QG-CLOSURE-01`; owner review pending): исходный assessment
  fingerprint сохранён, additive AASIST-L блок проверяется обратной проекцией
  к полному историческому SHA, текущий SHA реализации отражается отдельно.
  Закрытая VRC2 isolation допускает только соответствующий каталог 14 или 15 IDs,
  сохраняя пять CORE и исключая AASIST-L/VRC2 из scoring. Исторические исследовательские
  результаты, код runtime/scoring и sdist provenance guard этой коррекцией не меняются.

### 2026-10-22

- **[ANALYZERS] Реализован отдельный разрешённый Stage 13 AASIST-L measurement-only
  scope** (`STAGE13-ML-AASIST-L-IMPLEMENTATION-01`; owner review pending).
  Добавлен один opt-in `EXPERIMENTAL` анализатор через прежний worker, без Findings
  и score; default enabled lists сохранены. Pinned offline bytes и optional
  `onnxruntime==1.31.0` обеспечивают CPU inference без PyTorch/GPU/downloader.
  Ансамбль явно пропускает только этот non-scoring ID, учитывая его в полноте;
  numerical scoring policy и denominator не меняются. Forensic validity,
  probability и production promotion не заявляются. Model handoff отделён от
  стандартного release kit; новая strict certification требует clean committed SHA.

### 2026-10-19

- По заданию `STAGE12-DOC-CODE-REALITY-RECONCILIATION-01` сверены текущая сводка
  и навигация по реализации на baseline `7da9cd1b31d3e88a2cc3d93ae7de77700858e3b4`.
  Добавлена карта исходников в PROJECT; уточнены активные профили, границы
  исторической сертификации и различие TTL workspace cleanup и result recovery.
  Код, конфигурация, методы, схемы и пороги не изменены.
- Отражён уже слитый PR #76 с изолированным worker-only VRC2 после research
  PR #75; принятый scope и ограничения находятся в
  [ROADMAP](ROADMAP.md#diploma-vrc2-prototype-applicability-sprint1).
  Это не production promotion и не новая сертификация.
- В ROADMAP зафиксирована пауза новой функциональной разработки по решению
  владельца до документационной сверки и независимого архитектурного review.
  Stage 12 остаётся IN_PROGRESS; будущие Macros и Stage 13+ не закрыты.

### 2026-10-13

- По owner authorization `STAGE12-DIPLOMA-ENSEMBLE-SPRINT1` добавлена отдельная
  политика `diploma_ensemble_v1@0.1.0`: нормализация существующих результатов
  14 анализаторов, начальные эвристические коэффициенты, семейства с уменьшением
  коррелирующих вкладов и объяснимый сводный сигнал. Политика включена только
  в diploma config; исторический `score_model_v1` сохранён. Точная спецификация
  принадлежит `PROJECT.md` §10.8 и таблице нормализации в `METHODS.md`.
- WebUI показывает существующие summary/explanation и явно называет дипломную
  шкалу эвристической. Публичные/config схемы и зависимости не расширены;
  analyzer outputs и научные dispositions сохранены, probability остаётся null.
  Добавлены математические, регрессионные и сквозные проверки. Реализация
  ансамбля ожидает owner review; это не strict certification.
- По разрешению владельца `STAGE12-DIPLOMA-ENSEMBLE-SPRINT1-R1` исправлена итоговая
  нормализация: знаменатель выводится из канонических семейств, их весов
  и действующего правила уменьшения вкладов. Максимум текущей политики равен
  100 для всех типов медиа; недоступные свидетельства не уменьшают ёмкость.
  Нормализаторы, семейства, веса, пороги и историческая модель сохранены.
  Обновлены арифметические/сквозные проверки и review bundle; исправление ожидает
  owner review и не означает межмедийной статистической калибровки.
- Зафиксировано подтверждение владельца: предыдущий analyzer expansion
  Sprint 1 **OWNER ACCEPTED / MERGED**, PR #70, main merge commit `97b1f0b`.

### 2026-10-12

- По owner authorization `STAGE12-DIPLOMA-ANALYZER-EXPANSION-SPRINT1` разрешён
  отдельный дипломный experimental tier с неизменными scientific/production
  dispositions. CORE каталог пяти методов сохранён; runtime-композиция
  дополнена девятью first-party measurement-only анализаторами. Maturity
  хранится только внутри каталога, public/config схемы и риск не менялись.
- Добавлены diploma config с сохранением измерений, отображение индивидуальных
  результатов в WebUI и focused/сквозные проверки. Последующая owner acceptance
  и merge PR #70 зафиксированы записью от 2026-10-13; это не production promotion,
  strict certification или закрытие этапа.
  Спецификации — `METHODS.md`, статус — `ROADMAP.md#diploma-sprint1`.

#### Decision

- **[Stage 12 / Macro 4 / M4-R2] Владелец принял закрытие VRC-DENSE-1 Stage A
  с engineering failure и disposition G5 DEFER.** Предобъявленная composite
  матрица завершена: 144 cells, 133 VALID и 11 LOCAL_FAIL; G2 FAIL и G3 PARTIAL
  сохранены. Синтетическая измеримость не даёт оснований для real-source
  validation или production promotion. Stage B не разрешена, дальнейший полный
  Stage A rerun не планируется. Актуальные статус и методическая интерпретация —
  в [ROADMAP](ROADMAP.md#video-m4r2-closeout) и [METHODS](METHODS.md#video-m4r1).
  Macro 4 остаётся IN_PROGRESS; P1, корпус, production и runtime не изменены.

### 2026-09-25

#### Decision

- **[Stage 12 / Macro 2] Image Analyzer Expansion — Wave 1 закрыт: DONE / CLOSED.**
  По принятым исследовательским результатам в production продвинут ровно один
  новый анализатор — `image_jpeg_double_quantization@1.0.0`
  (DQ-HIST-1 / DQ-R3C-1); production-каталог содержит пять анализаторов.
  Grid оставлен `DEFERRED_RESEARCH_ONLY`, noise, resampling и thumbnail —
  `RESEARCH_ONLY / WEAK_SIGNAL`: свидетельства не обосновали их production-допуск.
  После документационных исправлений M2-HR1 / HR3 / HR5 независимая финальная
  проверка M2-HR6 получила `PASS` и принята владельцем; оставшихся
  BLOCKER/MAJOR/MINOR findings нет. M2H-D01 перенесён в Macro 6 и не блокирует
  закрытие. Контракты методов и Profile B сохранены. Проверки и strict
  certification M2-H относятся к прежнему SHA; M2-HR6 их не повторял.
  После M2-CLOSE владелец выполнил полный quality barrier на closure commit
  `dbc24e32c028808f599a7d9982f6776cfe014b3c` — `PASS`: **2792 passed / 17 skipped**,
  coverage **90%**, CLI smoke `PASS`. Strict certification на этом чистом
  committed SHA — `PASS`, `certified=true`; source SHA оставался стабильным,
  рабочее дерево — чистым от начала до конца проверки. PR #67 слит в main
  как `dee248b6ea2d7054c4e30d95c114d123a77918df`; merge tree идентичен
  сертифицированному closure tree. Сам merge commit отдельно не проходил
  сертификацию.

### 2026-09-24

#### Added

- **Stage 12 / M2-A — реализация принятого DQ.** Добавлен
  `image_jpeg_double_quantization@1.0.0` в существующий каталог с demand
  `jpeg_coefficients` и штатным формированием слабого признака истории
  JPEG-сжатия. Основание — принятый владельцем DQ-HIST-1 / DQ-R3C-1;
  правило и ограничения не изменены. Публичные схемы, зависимости и
  конфигурационный пример сохранены. Приёмка реализации отражается в ROADMAP.

### 2026-09-23

### Изменено

- **[Governance] Разделены полномочия документов по областям.** `METHODS.md`
  введён как владелец конкретных принятых forensic-методов; provenance/licensing
  остаётся в `REFERENCES.md`. Постоянный workflow сосредоточен в `AGENTS.md`:
  baseline, запрет Git mutations, проверки, owner acceptance, certification и
  Graphify REBUILD_POLICY. Research-свидетельства отделены от production-методов,
  чтобы имя кандидата или научная ссылка не разрешали реализацию автоматически.
  `ROADMAP.md` отражает начало Macro 2 и остановку M2-A на method/provenance gate.
  Продуктовое поведение и контракты не менялись; методы DQ/grid не выбраны.

- **[Stage 12/Macro 1] Документально закрыт Forensic Preprocessing Foundations —
  DONE / CLOSED / owner accepted.** M1-A–M1-G и targeted remediation приняты
  владельцем и закоммичены. Первичный M1-H дал `REMEDIATE`: M1H-F01 (HIGH) —
  потеря cleanup barrier при вторичном прерывании artifact close; M1H-F02 (LOW) —
  противоречивые статусы M1-G/M1-H. Remediation сохраняет исходный unresolved
  barrier и семантику прерывания, удерживая admission до подтверждения безопасности/reap;
  текущие статусы нормализованы. Оба замечания `CLOSED`, финальный независимый
  повторный M1-H — `PASS`, actionable findings — 0. Strict clean-tree certification
  на `625b9e83f133fb0ae31a4b90e9e1288bff96f69c` — `PASS`, требование Graphify rebuild
  выполнено. Свидетельства, хэши и принятые ограничения записаны в `ROADMAP.md`,
  раздел M1-H. Public contract drift и регрессии текущих анализаторов отсутствуют.
  Этот инкремент меняет только документацию; Stage 12 остаётся `IN_PROGRESS`,
  Macro 2 — следующий запланированный Macro, ещё не начат.

### 2026-09-22

### Изменено

- **[Stage 12/Macro 1/M1-G] Ограничен допуск forensic preprocessing внутри interpreter.**
  Измерения показали, что native working set существенно превышает artifact bytes.
  Введены два одновременных forensic dispatch без очереди; unresolved child удерживает
  слот через cleanup barrier. Hard OS RSS quota и межпроцессная гарантия не заявляются.
  Предел 16 representations сохранён: generic и dense timing имеют разные semantics,
  а длинная композиция из 18 записей остаётся явным resource rejection. Нормативные
  гарантии и ограничения находятся в `CONTRACTS.md` §7.5.

### Исправлено

- **[Stage 12/Macro 1/M1-G] Закрыты неконечный process timeout и позднее переполнение metadata.**
  `NaN`/`Inf` timeout отклоняется до child start; полный forensic metadata envelope
  проверяется в preprocessing до worker transport. Public API, зависимости,
  production analyzers и result/risk/completeness semantics не изменены.

### 2026-09-21

### Изменено

- **[Stage 12/Macro 1/M1-F] Реализованы dense video windows и региональные A/V timing facts.**
  Pixels и timestamps связаны одним bounded FFmpeg decode и проверкой RGB checksum.
  Прежняя заготовка sample-index mapping заменена точными региональными endpoints:
  AV demand зависит от timing, без precision audio/STFT и без предположения
  непрерывности между окнами. Причина — исключить ложную связь независимых decode
  и ненужную обработку audio samples. Внутренний контракт принадлежит §7.5
  `CONTRACTS.md`; public API, зависимости и текущие анализаторы не изменены.

- **[Stage 12/Macro 1/M1-D] Реализованы source-precision audio windows и numeric STFT.**
  Hybrid facts отделяют stream declarations от наблюдений того же bounded decode;
  фактическое покрытие подтверждается PTS/sample counts, integer codes сохраняются
  в int32, floating samples — в float64 без clipping. Framing без padding и
  periodic Hann/rFFT/magnitude/power используют существующий NumPy и общий
  artifact/process budget. Причина — предоставить будущим анализаторам точные
  числовые представления без изменения PCM16 consumers. Публичные контракты,
  зависимости, текущие четыре анализатора и риск-семантика не изменены;
  внутренние определения и ограничения принадлежат §7.5 `CONTRACTS.md`.

- **[Stage 12/Macro 1/M1-B] Реализованы original image/JPEG representations по demand.**
  Добавлен точный runtime pin `pyjpegio==0.3.0`: native coefficients читаются
  только в bounded private child после собственного структурного preflight.
  Общий process runner поддерживает одновременный bounded stderr; warnings
  отклоняются без raw output в результатах. Original facts связаны с SHA-256,
  EXIF mapping и исходными component/table IDs; int32 artifacts используют
  прежний registry/budget/cleanup и immutable numeric reader. Причина — дать
  будущим анализаторам исходные JPEG наблюдения без пересчёта DCT из PNG.
  Installed-wheel smoke расширен на этот путь. Текущие анализаторы, PNG,
  public API/domain/config и риск-семантика не изменены; контракт — §7.5
  `CONTRACTS.md`, provenance и ограничения RSS — `REFERENCES.md`.

- **[Stage 12/Macro 1/M1-A] Утверждены внутренние forensic contracts.**
  Приняты owner gates G1–G5; точные условия принадлежат `CONTRACTS.md` §7.5.
  Существующие requirements расширены закрытыми capabilities и объединением
  зависимостей активного каталога. Добавлены immutable типизированные facts,
  opaque numeric descriptors, source/artifact binding, внутренние resource
  ceilings, EXIF 1–8 mapping и JPEG preflight до native coefficient allocation.
  Это основание для последующих производителей B–F: извлечение в M1-A не
  выполняется, новые зависимости не добавлены. Четыре текущих анализатора,
  public API/domain, риск, полнота и YAML сохраняют прежние контракты.

### 2026-09-20

### Решения

- **[Stage 12/Macro 0 Pass 2] Владелец окончательно выбрал Apache License 2.0.**
  Для собственного кода добавлены официальный неизменённый `LICENSE`, SPDX
  metadata `Apache-2.0` и `license-files`. Лицензия передаётся в sdist/wheel
  и как обязательный файл release kit с существующим manifest/hash-контролем;
  ожидания поставки и тесты обновлены. Сторонние материалы сохраняют собственные
  условия. Отдельный NOTICE не создан из-за отсутствия применимого содержания
  в текущей поставке; внешние ffmpeg/ffprobe по-прежнему не включены.

- **[Stage 12/Macro 0] Владелец открыл Analyzer Expansion, Licensing & Product
  Validation.** Приоритетом после закрытого Stage 11 принято расширение
  детерминированных/классических анализаторов с общей предобработкой и повторным
  использованием ядер изображений/аудио для видео. ML-реализация отложена
  в Stage 13+; CPU-only, offline, ограниченное выполнение, закрытый каталог,
  консервативная корреляция и гарантии установленного wheel сохраняются.
  План Macro 0–10 и будущая продуктовая проверка зафиксированы в `ROADMAP.md`;
  наблюдения ручного знакомства с продуктом направлены в Macro 7–8.
- **[Лицензирование] Формализована политика происхождения и коммерческой
  применимости.** `REFERENCES.md` разделяет метод, код, библиотеки, внешние
  программы, модели, веса и данные, содержит текущую проверку зависимостей
  и сравнение Apache-2.0/MIT для решения владельца. Лицензия FakeDetector
  остаётся `OPEN`; предпочтение Apache-2.0 не является выбором. Stage 12
  и Macro 0 остаются `IN_PROGRESS`. Этот проход меняет только документацию,
  не реализацию, контракты, зависимости или артефакты поставки.

### 2026-09-19

### Изменено

- **[Stage 11/Macro 8] Final Whole-Project Audit / Certification / Graphify Review
  завершён и принят владельцем.** Первоначальный вердикт `REMEDIATE`:
  M8-A01/M8-A02 — MEDIUM, M8-A03/M8-A04 — LOW; все четыре — `CLOSED` после
  ограниченной ремедиации в commit `0167f78e2ab18a7b297807e9cb3fa19f69b6a7ec`.
  Усилены provenance sdist (fail-closed, Graphify исключён) и владение процессом
  сразу после `Popen`; глубокая рекурсия YAML безопасно завершается через
  `ConfigurationError` и CLI exit `2`; два текущих Stage-имени заменены именами
  по ответственности. Итог: `1944 collected`, `1927 passed / 17 skipped`,
  покрытие `90%`; полный quality barrier — `PASS`. Проверка полного diff
  владельцем, независимый целевой повторный аудит GPT-6 Astra High, strict
  clean-SHA installed-artifact certification на указанном commit и финальная
  проверка закрытия GPT-6 Astra High — `PASS`; actionable findings — `0`.
  Владелец принял Graphify `REBUILD_POLICY`: текущий граф `STALE`, генерация
  ручная, данные ignored/untracked и исключены из sdist. Граф не пересобирался;
  полная политика и доказательства закрытия записаны в `ROADMAP.md`, Macro 8.

- **[Stage 11/Closure] Post-MVP Normalization & Hardening — DONE / CLOSED.**
  Macros 0–8 — `DONE / owner accepted`; текущего Macro нет. Финальный аудит,
  ремедиация, независимые проверки и строгая сертификация подтвердили гарантии
  MVP A–R (`PASS`), отсутствие actionable findings и
  `CURRENT_ARCHITECTURE_RESIDUE=0`. Рекомендация закрыть Stage 11 — `YES`.
  Stage 12+ остаётся `AFTER_MVP / NOT_STARTED` и требует отдельного решения
  владельца. Это документационное закрытие; версия продукта остаётся `0.1.0`.

- **[Stage 11/Macro 7] Release Tooling Normalization завершён и принят
  владельцем.** `generate_stage10_demo_media.py`, `verify_stage10_package.py`
  и `verify_stage10_release.py` переименованы соответственно в
  `generate_release_demo_media.py`, `verify_release_package.py` и
  `verify_release.py`; текущие тесты также названы по ответственности.
  Совместимые обёртки не оставлены: поддерживаемого внешнего контракта на старые
  имена не обнаружено. Verifier размером около 2207 строк существенно
  декомпозирован: координатор `scripts/verify_release.py` использует закрытый
  пакет `scripts/release_tooling/` (`common`, `build`, `kit`, `environment`,
  `demo`, `transport`, `server`, `probes`, `reporting`). Зависимости ацикличны,
  закрытые модули не импортируют координатор; tooling остаётся вне runtime
  пакета продукта. Сохранены strict clean-tree/HEAD/source-status проверки,
  явно несертифицирующий development mode, Windows 11 x64 / Python 3.12,
  source → sdist → wheel, constraints из `uv.lock`, точный состав kit,
  manifest `1.0`, SHA-256, безопасное извлечение ZIP, свежее внешнее venv,
  установка точного проверенного wheel, provenance/изоляция checkout,
  равенство зависимостей, реальные CLI/API/WebUI, анализ image/audio/video,
  persistence/restart retrieval, cleanup/graceful shutdown, завершение своих
  процессов, сокрытие секретов и финальная проверка source/kit integrity.
  Усилена безопасность startup: при исключении после spawn и до передачи
  владения координатору `BaseException`-пути завершают свой процесс. Покрыты
  `RuntimeError`, `KeyboardInterrupt`, `SystemExit`, `BaseException`, initial
  и restart startup, terminate → bounded wait → kill; двойного cleanup/reap
  не обнаружено. Добавлены 23 граничных случая release tooling: baseline
  `1883 collected`, `1866 passed, 17 skipped`; итог `1906 collected`,
  `1889 passed, 17 skipped`; покрытие осталось `90%`. Целевые наборы demo
  handoff / packaging / verification / boundaries: `8 / 4 / 29 / 23 passed`.
  `uv lock --check`, Ruff, mypy, pytest, pre-commit, `git diff --check` и product
  CLI help — `PASS`. Owner complete-diff review и независимый аудит GPT-6 Astra
  Medium — `PASS`; `BLOCKER 0`, `HIGH 0`, `MEDIUM 0`, `LOW 0`.
  После commit `abe8270e967470d12b4bed25e690f264e9b52849` строгий запуск
  `uv run python scripts/verify_release.py` прошёл:
  `overall_status=passed`, `certification_mode=strict`, `certified=true`,
  `source_sha_stable=true`, `source_tree_clean=true`. SHA в начале и конце
  совпал с этим commit, оба source status пусты; gate не изменил репозиторий.
  Подтверждены точный wheel из sdist, 8 файлов kit, manifest/ZIP/hashes,
  безопасное чистое извлечение, установка wheel из проверенного ZIP во внешнее
  venv без editable/checkout/dev-only зависимостей, dependency comparison
  `25/25`, реальный CLI/API/WebUI и завершённый анализ demo image/audio/video.
  Canonical persistence проверен; после restart получены все четыре прежних
  результата, прежний результат отображён WebUI. Workspaces/quarantine residue
  отсутствуют, demo media ограничены своим каталогом, два своих серверных
  процесса завершены, listeners закрыты без широкой системной очистки.
  Graceful Windows `CTRL_BREAK_EVENT`: return code `3`, lifecycle shutdown
  markers подтверждены. Runtime-поведение продукта не изменилось: API
  routes/schemas, WebUI behavior/auth, config и persisted result schemas,
  lifecycle, analyzers, risk/completeness/recommendation, зависимости продукта
  и `uv.lock` сохранены. Stage 11 остаётся `IN_PROGRESS`; Macro 8 —
  `NOT_STARTED / next action`. Сертификация tooling Macro 7 не заменяет
  финальную whole-project сертификацию Macro 8; Macro 8 и Graphify review не
  начинались. Подробные результаты закрытия — в `ROADMAP.md`, Macro 7.

- **[Stage 11/Macro 6] Tests / Comments / Documentation Normalization завершён
  и принят владельцем.** Реализация закоммичена; нормализованы тесты и текущая
  техническая документация после Macros 1–5 без изменения публичного поведения.
  Воспроизведён изолированный цикл импортов `result_finalization`/`lifecycle`;
  импорт `TerminalTaskFacts` перенесён под `TYPE_CHECKING`, оба порядка импорта
  проходят в свежих процессах. Документированный публичный Python-интерфейс
  сохранён; потребителей удалённого связывания во время выполнения или через
  рефлексию нет. Тестовые модули execution, resource budget и assessment получили
  имена по текущей ответственности; восемь artifact-тестов перенесены в
  `tests/test_workspace_artifacts.py` с сохранением 26 параметризованных случаев.
  Два AST-эквивалентных intake config builder объединены в `tests/support/intake.py`.
  Значимые тесты, fixtures, assertions и параметризация сохранены; collection
  выросла с 1881 до 1883 только за счёт двух проверок порядка импортов.
  Реальный integration-тест усилен проверкой приоритета живого `TaskRegistry`
  в `PERSISTENCE` и перехода к сохранённому `ResultRepository` после терминальной
  фиксации и удаления задачи. Технические комментарии/docstrings нормализованы
  на английском по ответственности; lifecycle Stage-контракты, совместимые имена,
  коды ошибок и исторические Stage/Increment-записи сохранены.
  `PROJECT.md` и `CONTRACTS.md` синхронизированы с закрытым каталогом четырёх
  production-анализаторов, тестовыми fake-анализаторами, обязанностями выполнения,
  формирования признаков, оценки и финализации, описаниями артефактов,
  предобработки и внешних систем. Устаревший финальный раздел 6 ROADMAP удалён
  вместе с пояснением и инструкцией; Definition of Done сохранён, связанного SVG
  не существовало. Изолированный result finalization: `15 passed`; целевой набор
  аудита: `286 passed, 1 skipped`; полный набор: `1866 passed, 17 skipped`,
  покрытие `90%`. `uv lock --check`, Ruff, mypy, pre-commit, `git diff --check`,
  CLI help и оба порядка импортов в свежих процессах — `PASS`.
  Независимый аудит GPT-6 Astra Low: финальный вердикт — `PASS`, замечаний,
  требующих исправления, нет. Stage 11 остаётся `IN_PROGRESS`; следующая задача —
  Macro 7, Release Tooling Normalization (`NOT_STARTED / next action`).
  Работы Macro 7/8 не выполнялись.

- **[Stage 11/Macro 5] Technical Debt / Config / Test-Support Cleanup завершён
  и принят владельцем.** Реализация закоммичена; выполнена точечная нормализация
  технического долга, конфигурации и тестовой поддержки. TD01: удалён
  подтверждённо мёртвый `_ALLOWED_MIME_TYPES`, поведение MIME/форматов/сигнатур
  не изменено. TD02: поля и имена схемы `1.0` сохранены;
  `error_handling.hide_internal_error_details` допускает только `true`,
  `external_systems.enabled` — только `false`. Неподдерживаемые ранее неактивные
  противоположные значения отклоняются при валидации конфигурации. Defaults,
  `schema_version=1.0`, поддерживаемый канонический JSON и идентичность config
  snapshot сохранены; раскрытие внутренних исключений и внешние интеграции
  не добавлены. TD03: framework fake-анализаторы и fake worker definitions
  удалены из production-пакета `fakedetector` и каталога; они находятся только
  в `tests/support` и отсутствуют в wheel. Production-каталог содержит прежние
  четыре доверенных first-party built-in анализатора и не разрешает и не
  выполняет `framework_test.*`. Узкий private resolver с явной инъекцией
  сохраняет реальные Windows-spawn тесты без plugin architecture, dynamic
  discovery, import-by-string, plugin entry points или управления resolver
  через конфигурацию. Сохранены analyzer IDs, версии, группы и production
  worker keys, закрытый каталог Macro 3, имена по ответственности и HTTP-слои
  Macro 4, lifecycle/risk/completeness/persistence и публичные контракты
  API/CLI/WebUI/result. Целевая проверка реализации: `367 passed,
  3 skipped`; независимый целевой аудит: `295 passed`, без пропусков; полный
  suite: `1864 passed, 17 skipped`, покрытие `90%`. Lock, Ruff, mypy,
  pre-commit, diff-check, CLI, AST, canonical snapshot, pickle/spawn и
  installed-wheel checks — `PASS`. Независимый аудит GPT-6 Astra Medium:
  финальный вердикт — `PASS`, замечаний, требующих исправления, нет.
  Stage 11 остаётся `IN_PROGRESS`; следующая задача — Macro 6, Tests / Comments /
  Documentation Normalization (`NOT_STARTED / next action`).

- **[Stage 11/Macro 4] Product Naming & Architecture Normalization завершён и
  принят владельцем.** Выполнена внутренняя архитектурная нормализация:
  `_stage5_resources.py` переименован в `_generated_artifact_budget.py`, а
  `lifecycle/_stage5.py`, `lifecycle/_stage6.py` и `lifecycle/_stage7.py` — в
  `lifecycle/_analysis_execution.py`, `lifecycle/_finding_formation.py` и
  `lifecycle/_assessment.py`. Основные сервисы получили имена
  `AnalysisExecutionService`, `FindingFormationService` и
  `AnalysisAssessmentService`; связанные private transport/resource symbols
  также нормализованы по ответственности. A03 закрыт переносом общего mapping
  HTTP-статуса терминального исхода intake в нейтральный `_http_status.py`:
  API и WebUI используют одну политику, зависимости WebUI от реализации API
  adapter больше нет. Compatibility identifiers, включая
  `stage5_resource_limit`, и lifecycle state/data contracts `Stage5TaskData`,
  `Stage6TaskData`, `Stage7TaskData` сохранены. Это не ребрендинг и не изменение
  публичных контрактов: package name, CLI, env vars, analyzer IDs, схемы,
  API routes, persisted result format, версия `0.1.0`, auth, risk/completeness
  и lifecycle-поведение не изменены. Compatibility shims, plugin architecture
  и новые зависимости не добавлены. Самопроверка реализации, полный review diff
  владельцем и независимый архитектурный/regression-аудит GPT-6 Astra Low
  завершены; аудит подтвердил семантическую/AST-эквивалентность и импорты из
  установленного wheel. Итоговая валидация: `1848 passed, 17 skipped`, покрытие
  `90%`; lock, Ruff, mypy, pre-commit, diff-check и CLI — `PASS`. Финальный
  независимый вердикт — `PASS`. Stage 11 остаётся `IN_PROGRESS`; следующая
  задача — Macro 5, Technical Debt / Config / Test-Support Cleanup.

- **[Stage 11/Macro 3] Analyzer Registration Normalization завершён и принят
  владельцем.** Один authoritative static internal catalog теперь определяет
  production built-in анализаторы и централизует их identity, version, media,
  factory, typed settings, preprocessing requirements и trusted result-contract
  metadata. Runtime registry, worker resolution, Stage 5 completeness и Stage 6
  validation выводят соответствующие представления из этого каталога; порядок
  выполнения остаётся порядком конфигурации, а Stage 7 completeness использует
  точный validated active analyzer plan. Каталог остаётся закрытым доверенным
  first-party механизмом без plugin API, dynamic discovery и third-party loading.
  Import-time construction production analyzer instances удалён, при этом
  consistency конкретной реализации с каталогом и worker-side instance validation
  сохранены. Алгоритмы анализаторов, публичные схемы, API/config/CLI-контракты и
  семантика риска не изменены. Implementation self-review, owner review,
  independent audit, remediation `M3-AUD-001` и focused independent re-audit
  завершены; финальный независимый вердикт — `PASS`. Stage 11 остаётся
  `IN_PROGRESS`; следующая задача — Macro 4, Product Naming & Architecture
  Normalization.

- **[Stage 11/Macro 2] Runtime State Retention завершён и принят владельцем.**
  `TaskRegistry` теперь хранит только незавершённую live/recoverable работу, а
  `ResultRepository` — завершённую историю; успешно сохранённые `FINISHED` задачи
  точно вытесняются без terminal cache, TTL или LRU. Persistence failure остаётся
  live в `PERSISTENCE`, unsafe/deferred cleanup — live/recoverable. Terminal
  preparation завершается до persistence, а успешный `save()` предшествует
  подготовленному commit `FINISHED` и exact eviction. Fast-submit и
  repository-backed reads корректны после быстрого eviction, idle worker не
  удерживает завершённую задачу, полная безопасная status error projection
  сохранена. Owner review, независимый аудит и focused remediation re-audits
  завершены; финальный независимый вердикт — `PASS`. Stage 11 остаётся
  `IN_PROGRESS`; следующая задача — Macro 3, Analyzer Registration Normalization.

### Исправлено

- **[Stage 11/Macro 1] Confirmed Defect Remediation завершён; D01–D04 исправлены
  и приняты владельцем.** Исправлена классификация M4A с attached cover art;
  неподдерживаемые non-ASCII WebUI Basic credentials безопасно отклоняются при
  startup; патологическая вложенность `source_context` получает управляемый
  validation response; CLI безопасно обрабатывает ошибки конфигурации
  анализаторов. Targeted regression suite: `219 passed`; полный pytest: `1813
  passed, 17 skipped`; coverage: `90%`; lock, Ruff, mypy, pre-commit,
  smoke-проверки и diff-check — `PASS`; owner implementation review — `PASS`.
  Stage 11 остаётся `IN_PROGRESS`, версия продукта — `0.1.0`.

### 2026-09-18

### Изменено

- **[Post-MVP planning] Завершён whole-codebase audit и введён Stage 11 —
  Post-MVP Normalization & Hardening.** Аудит завершился с вердиктом
  `READY_FOR_NORMALIZATION_PLANNING` без blocker/high findings; `ROADMAP.md`
  фиксирует Macro 0–8: Macro 0 завершён и принят владельцем, Macro 1 — следующий.
  Существующий блок будущих расширений перенумерован из Stage 11+ в Stage 12+
  без изменения
  продуктовых приоритетов. Версия продукта остаётся `0.1.0`; runtime-поведение
  этим документационным изменением не меняется.
- **[Stage 10/Closure] Сборка, упаковка и демонстрация MVP `0.1.0` завершены;
  Stage 10 — `DONE / CLOSED`.** Macro 1–3 приняты владельцем: подготовлены
  воспроизводимый release kit с wheel и ZIP и сквозная проверка установленного
  артефакта (installed-artifact E2E gate). Findings `S10-A01`–`S10-A04` исправлены
  и закрыты; independent post-remediation audit — `PASS`. Strict clean-SHA
  certification — `PASS` на remediation baseline
  `7ee5e27755f4bb8f18a0a3924f8b79a1eb8e5217`, предшествующем этому
  документационному закрытию. Версия продукта не изменена; подробная история
  закрытия зафиксирована в `ROADMAP.md`.

### Добавлено

- **[Stage 10/Macro 3] Добавлен финальный release assembler и installed-artifact
  gate.** Единый инструмент собирает sdist и wheel из него, механически
  экспортирует runtime constraints, формирует recipient-facing release kit,
  manifest с SHA-256 и versioned ZIP, проверяет безопасный inventory и чистую
  распаковку, после чего устанавливает exact ZIP wheel во внешний fresh venv.
  Реальный установленный CLI запускается двумя OS processes и через loopback
  HTTP подтверждает health, Basic/Bearer, WebUI upload, API image/audio/video,
  каноническую JSON persistence, cleanup, restart retrieval и signal-aware
  graceful shutdown. Strict режим требует clean source tree; `--development`
  выполняет тот же функциональный gate, но явно сохраняет `certified=false`.
- **[Stage 10/Macro 2] Добавлен пользовательский handoff и воспроизводимая
  демонстрация установленного MVP.** README и единое подробное руководство
  разделяют действия производителя и получателя exact wheel + constraints,
  описывают требования Windows, конфигурацию и секреты, WebUI/API,
  интерпретацию результата, persistence/restart, границы безопасности и
  диагностику. Независимый от tests/source helpers generator создаёт и проверяет
  bounded Profile B PNG/WAV/MP4; generated media в Git не хранится.
- **[Stage 10/Macro 2] Добавлен безопасный `.env.example`.** Он содержит только
  пустые `MEDIA_ANALYZER_API_TOKEN` и
  `MEDIA_ANALYZER_WEBUI_CREDENTIALS`; документация явно фиксирует отсутствие
  dotenv autoload и необходимость process environment.
- **[Stage 10/Macro 1] Добавлена воспроизводимая проверка release-
  артефакта.** Harness собирает sdist, затем wheel из sdist,
  механически экспортирует runtime constraints из `uv.lock`,
  устанавливает exact wheel во внешнее fresh venv и проверяет
  dependency versions, import origin, CLI и WebUI resources.

### Изменено

- **[Versioning] Package version `0.1.0` получила один authoritative
  source.** Build metadata в `pyproject.toml` владеет package version, а
  `fakedetector.__version__`, FastAPI metadata и default
  `server.application_version` читают installed distribution metadata.
  Явный provenance override сохранён; schema, risk-model и analyzer
  versions не изменены.
- **[Build] Build backend зафиксирован как `hatchling==1.32.3`.**
  Причина: исключить неконтролируемое изменение build tool при
  повторной сборке; runtime dependency set не изменён.

### Решение

- **[Stage 11/Runtime state] После успешного `FINISHED` завершённая история
  становится repository-only.** `TaskRegistry` должен владеть только live/
  unfinished работой, а `ResultRepository` — завершённой историей; постоянный
  terminal cache и политики TTL/LRU/FIFO не вводятся. После eviction отсутствующий
  persisted result означает `404`, а повреждение или storage failure —
  управляемую storage/internal error. Реализация отложена до Macro 2.
- **[Stage 11/Analyzers] Нормализация регистрации ограничена first-party built-in
  analyzers.** Внешний plugin loader, каталог `mods`, динамическая загрузка
  стороннего Python и plugin marketplace/API не входят в Stage 11. Реализация
  отложена до Macro 3.
- **[Stage 10] Зафиксированы distribution decisions MVP.**
  Гарантируемый baseline — Windows 11 x64, Python 3.12, CPU-only;
  основной install artifact — wheel; FFmpeg/ffprobe — внешние
  prerequisites; standalone executable, installer и публикация не входят в
  scope. Runtime constraints не хранятся как второй lock и всегда
  генерируются из `uv.lock`.

### 2026-09-17

### Изменено

- **[Stage 9/Closure] Stage 9 закрыт после independent post-remediation audit с
  `PASS`.** Findings `S9-A01` и `S9-A02` имеют статус `CLOSED`; новых findings
  нет (`0 BLOCKER`, `0 HIGH`, `0 MEDIUM`, `0 LOW`). Финальный barrier:
  `1763 passed, 17 skipped`, coverage `90%`. Следующим этапом становится Stage 10,
  который остаётся `NOT_STARTED`.

### Исправлено

- **[Stage 9/S9-A01] Multipart parsing теперь подтверждает полное завершение
  сообщения.** Возврат `FormData` от Starlette больше не считается достаточным:
  boundary требует фактического `on_end` от `python-multipart`, а ASGI body stream
  должен завершиться нормально. Оборванная последняя file/field part возвращает
  существующий `400 invalid_multipart` до регистрации; созданные parser spool
  закрываются.

- **[Stage 9/S9-A02] Receive/parse deadline усилен синхронными monotonic
  checkpoints.** Один absolute deadline проверяется на stream boundary и сразу
  после завершения parser до возврата `FormData`, поэтому готовые без suspension
  chunks и длительная синхронная parser work больше не обходят лимит.
  `asyncio.timeout()` сохранён для отмены блокирующего receive. Публичный
  контракт, конфигурация, schema и зависимости не изменены.

Оба finding независимого финального аудита исправлены в реализации, но Stage 9
остаётся `IN_PROGRESS`: owner review и independent post-remediation audit ещё не
выполнены. Stage 10 остаётся `NOT_STARTED`.

### 2026-09-16

### Добавлено

- **[Stage 9 Macro 4/E2E] Добавлено полное production-composed доказательство
  Profile B.** Generated network-free image/audio/video fixtures проходят API
  через Stage 3–8 до сохранённого `AnalysisResult`; representative WebUI,
  restart без старого `TaskRegistry`, rejection, infrastructure/persistence/
  cleanup failures, auth/body guards, deterministic concurrency и graceful
  shutdown проверяются отдельными full-path сценариями. Публичная схема,
  маршруты и production behavior не расширялись.

- **[Stage 9 Macro 4/Measurement] Добавлен воспроизводимый informational
  resource harness.** `scripts/measure_stage9_profile_b.py` выполняет каждый
  Profile B workflow в свежем process и публикует structured JSON с wallclock,
  fixture/result sizes и доступной RSS metric без новой зависимости. Reference
  Windows measurement зафиксирован в `PROJECT.md` и `ROADMAP.md`; произвольный
  SLA, OS-level CPU/RAM quotas и изменение deployment limits не введены.

### 2026-09-15

### Исправлено

- **[Stage 9 Macro 2/Filesystem] Реализован targeted runtime-root и reparse
  hardening.** Sensitive temp/quarantine/result/log roots, direct workspace,
  source, result/log targets и artifact parents теперь проверяются на ordinary
  object type, symlink, junction и detectable Windows reparse point в безопасных
  checkpoints. Janitor и quarantine retain/report suspicious objects до
  `shutil.rmtree()`/rename; result repository сохраняет atomic same-directory
  write, дополнительно проверяя root/temp/destination и descriptor identity.
  Новые directories запрашивают private stdlib mode, существующие ACL не
  переписываются; Windows ACL isolation и residual hostile-same-account races
  честно зафиксированы как deployment prerequisite/ограничение без pywin32,
  новых dependencies, config или domain schema.

### Безопасность

- **[Stage 9 Macro 3/HTTP transport] Добавлена bounded receive/parse boundary
  до Stage 3 registration.** Полный mutation body потоково ограничен формулой
  max configured per-media bytes + 1 MiB multipart envelope с независимым
  actual-byte counting; `Content-Length` служит только ранней оптимизацией.
  Bearer и HTTP Basic/same-origin guards остаются раньше body consumption,
  `server.request_timeout_seconds` ограничивает receive+parse, partial framework
  spool закрывается, а API/WebUI принимают только строгую структуру своих
  multipart fields. Transport `413` и `400 invalid_multipart` не создают
  analysis ID, result links или workspace; Stage 3 per-media `413` сохранён.

- **[Stage 9 Macro 3/Media subprocess] Закрыт protocol/network input gap
  FFmpeg/ffprobe.** Все Stage 3/5 media input ограничены
  `-protocol_whitelist file` и остаются каноническими application-owned paths;
  `original_name` не входит в argv. Существующий общий bounded process primitive
  продолжает обеспечивать list argv, `shell=False`, disabled stdin,
  bounded/discarded stdout/stderr, timeout и terminate/kill/reap без нового
  process manager, dependency, config field или OS-level quota subsystem.

### 2026-09-14

### Исправлено

- **[Stage 9 Macro 1/Lifecycle safety] Сохранён cleanup safety barrier Stage 3 и
  закрыта pre-handoff race с janitor.** Причина: преобразование media-tool errors
  теряло признак незавершённого reader/process, а workspace появлялся до
  регистрации Stage 4 task. Теперь private barrier проходит до владельца cleanup,
  неподтверждённая безопасность запрещает unlink/quarantine, а temporary input
  owner координирует janitor и receiver commit короткими per-analysis claims и
  private per-resource lock без глобальной блокировки медленных callbacks или
  filesystem operations. Завершённая ordinary Stage 3 cleanup attempt снимает
  pre-handoff protection даже при `OSError`, оставляя residue существующему
  TTL/recovery; unresolved safety и interrupted physical operation продолжают
  сохранять protection. Domain/API lifecycle не изменён.

### Добавлено

- **[Stage 9 Macro 1/JSONL] Реализована безопасная структурная диагностика
  Stage 3–8.** Formatter пропускает только утверждённые поля и статические
  сообщения событий; зарегистрированы identity, terminal failure, handoff,
  cleanup/recovery, persistence, `FINISHED` и API errors. `request_id` HTTP error
  совпадает с `api_error`, а сбой emit/handler остаётся secondary side effect и
  не меняет business outcome.

### Решения

- **[Stage 9/Границы] Stage 9 разделён на четыре Macro и зафиксированы решения
  `S9-D01`–`S9-D06`.** Macro 1 не вводит filesystem hardening, HTTP body guard,
  E2E/performance envelope, durable recovery, retry или startup cleanup
  `.result-*.tmp`; для crash residue определена только безопасная диагностика и
  ручная maintenance procedure. Stage 9 имеет статус `IN_PROGRESS`, Macro 2 не
  начат.

### 2026-09-11

### Добавлено

- **[Stage 8 Macro 2/Прикладной слой] Реализован единый внешний вертикальный срез
  через `AnalysisApplicationService`.** API и WebUI используют один рабочий
  runtime, `FileIntakeService`, `TaskRegistry`, `ResultFinalizationService` и
  `ResultRepository`. Операции чтения статуса и результата отдают приоритет
  текущему состоянию `TaskRegistry`, поэтому записанный JSON не раскрывается до
  `FINISHED`; после перезапуска сохранённый терминальный результат остаётся
  доступен, а потерянная незавершённая задача без JSON становится неизвестной.

- **[Stage 8 Macro 2/API] Добавлен асинхронный API с задачами и тремя
  маршрутами.** Загрузка `multipart/form-data` принимает необязательный JSON
  `source_context`, возвращает фактические значения `status` и `stage`, применяет
  утверждённую смешанную семантику
  `202`/`400`/`413`/`415`/`422`/`500`/`503` и публикует только сохранённый
  канонический `AnalysisResult` 1.0. Модели ответов Pydantic, схема безопасности
  Bearer и фактические временные метки, допускающие `null`, отражены в OpenAPI;
  синхронный маршрут не добавлен.

- **[Stage 8 Macro 2/WebUI] Добавлен серверный WebUI на Jinja2.** Форма загрузки,
  страница статуса с `<meta refresh>`, канонический результат и безопасные
  страницы ошибок не содержат бизнес-логики оценки. HTML-маршруты исключены из
  OpenAPI, каталоги `static` и `templates` разрешаются относительно пакета и не
  регистрируются при отключённом канале. Отправка формы блокирует кнопку до
  завершения перехода, предотвращая повторную отправку во время загрузки.

- **[Зависимости] Добавлены `jinja2` и `python-multipart`.** Это две разрешённые
  зависимости рабочего окружения Macro 2 для серверного HTML и разбора
  `multipart/form-data`; SPA, каркас сеансов или аутентификации и дополнительные
  инфраструктурные зависимости не добавлены.

### Безопасность

- **[HTTP/Аутентификация] Bearer-токен API и пара HTTP Basic WebUI загружаются только из
  переменных окружения.** Отсутствующее обязательное значение безопасно
  останавливает запуск, сравнение выполняется через `secrets.compare_digest`, а
  `401` возвращает соответствующий `WWW-Authenticate`. Изменяющий состояние POST
  WebUI требует совпадения схемы, хоста и порта по `Origin` либо `Referer`;
  запросы с другого источника, некорректные значения, `Origin: null` и отсутствие
  подтверждения дают безопасный `403`. Cookie и состояние сеанса не введены.

- **[HTTP/Порядок проверок] Разбор формы выполняется после защитных проверок.**
  API проверяет Bearer до `request.form()`, а WebUI — HTTP Basic и совпадение
  источника. Некорректное тело `multipart/form-data` получает каноническую ошибку
  API либо безопасную HTML-страницу `400`; некорректное значение HTTP Basic
  всегда получает серверную страницу `401` с областью `FakeDetector`.

### Изменено

- **[Stage 8/Формальное закрытие] Stage 8 завершён со статусом
  `DONE / CLOSED`.** Macro 1 и Macro 2 завершены, независимый финальный аудит
  выполнен, findings `S8-A01`, `S8-A02` и `S8-A03` исправлены в remediation
  commit `7093922`. Post-remediation independent closure audit завершён с
  `PASS`, новых findings нет; Stage 9 имеет статус `NOT_STARTED`.

- **[Stage 8 Macro 2/Финализация] Уточнена типизация ошибок Stage 3.** Только
  `ResultFinalizationError` преобразуется в `result_write_failed` и HTTP `503`;
  неожиданный дефект часов, сборки или доменной валидации преобразуется в
  безопасный `internal_error` и HTTP `500` без раскрытия подробностей.

- **[Дорожная карта/Stage 8] Macro 2 реализован и проверяется перед закрытием
  Stage 8.**
  Stage 8 сохраняет статус `IN_PROGRESS` в ожидании проверки владельцем и
  независимого финального аудита; Stage 9 не начат, автоматические механизмы
  восстановления или повторной попытки сохранения не добавлены. Финальный
  целевой набор проверок: `291 passed`; полный pytest: `1671 passed, 3 skipped`,
  покрытие `90%`; остальные проверки всего проекта и проверка ресурсов пакета
  прошли.

### 2026-09-10

### Изменено

- **[Stage 8 Macro 2/Решения владельца] Закрыты открытые решения внешней
  границы.** Для следующего макроэтапа утверждены асинхронный API с задачами, три
  маршрута, фактические временные метки статуса, смешанная семантика HTTP-ответов
  при отклонении и HTTP Basic для WebUI. HTTP `4xx` зарегистрированного результата
  Stage 3 может содержать `analysis_id` и ссылки только после успешного
  канонического сохранения. Реализация API/WebUI не входит в Macro 1 и остаётся
  ближайшей работой Stage 8.

- **[Stage 8 Macro 1/AnalysisResult 1.0] До первого внешнего использования
  скорректирован контракт терминального результата без повышения версии схемы.**
  `AnalysisResult` остаётся `schema_version="1.0"`, допускает только терминальные
  статусы и `stage=finished`; фактические `file`, `queued_at`, оценка риска,
  рекомендация и результат очистки теперь могут быть `null`. Для `not_assessed`
  все счётчики и `coverage_ratio` равны `null`, а `missing_capabilities=[]`;
  подстановочные нули запрещены. Статусные и хронологические инварианты различают
  `completed`, `partial`, `rejected` и `failed`, сохраняют реально опубликованные
  факты анализаторов и признаков и не фабрикуют недостигнутые значения. Это
  исправление до первого внешнего использования: потребителей API/WebUI ещё не
  существовало, поэтому схема 2.0 и совместимость с миграцией не вводятся.

- **[Stage 8 Macro 1/Согласованность сохранения] Утверждена и реализована запись
  до терминальной фиксации `FINISHED`.** Принятая задача проходит
  `FACT_READY → отделённый TerminalTaskFacts → сборка результата → PERSISTENCE →
  ResultRepository.save() → FINISHED`. Ошибка записи не повторяет анализ или
  очистку, не меняет фактический основной статус и оставляет задачу в
  `PERSISTENCE` с безопасной ошибкой `result_write_failed`; автоматические
  повторная попытка и восстановление после перезапуска отложены до Stage 9.
  Зарегистрированный `Stage3Terminal` сохраняется синхронно, а сбой записи
  возвращает безопасную типизированную ошибку без фиктивного результата, кеша или
  гарантии восстановления.

- **[Stage 7/S7-A02] Долг тестового покрытия закрыт попутно во время Stage 8
  Macro 1.** Проверка срока выполнения сохранена перед публикацией Stage 7, а
  успешный `publish_stage7_assessment()` закреплён как граница фиксации без нового
  окна тайм-аута или сбоя после публикации. Регрессионные тесты подтверждают
  `processing_timeout / FAILED` до публикации и сохранение опубликованного исхода
  после неё. История и формальное закрытие Stage 7 не переписываются.

- **[Stage 7/Формальное закрытие] Stage 7 формально закрыт со статусом
  `DONE` после независимого read-only аудита.** Verdict аудита —
  `CLOSE_STAGE7_UNCHANGED`; correctness findings уровней `BLOCKER`, `HIGH` и
  `MEDIUM` отсутствуют. `S7-A01` (`LOW`) закрыт как документационная
  неточность: комментарий `config/config.example.yaml` теперь отражает
  подключённый production execution path Stage 7. `S7-A02` принят как
  `LOW / NON_BLOCKING / ACCEPTED_TEST_COVERAGE_DEBT`: отдельной
  regression-проверки истечения общего processing deadline именно во время
  Stage 7 assessment/publication нет, но текущий код содержит checkpoint и
  функциональный дефект не установлен. Долг тестового покрытия не блокирует
  Stage 8. Implementation barrier перед аудитом: `1511 passed, 2 skipped`,
  combined coverage `89.76%`, statements `92.23%` (`5937/6437`), branches
  `80.01%` (`1309/1636`). Independent final audit не повторял полный
  barrier и дополнительно выполнил узкий набор Stage 7/domain tests:
  `100 passed`; `git diff --check` — `PASS`. Stage 8 остаётся `NOT_STARTED`.

### Добавлено

- **[Stage 8 Macro 1/Хранение результатов] Реализован единый рабочий путь
  финализации результата.** Неизменяемый отделённый `TerminalTaskFacts`
  извлекается `TaskRegistry` только в `FACT_READY`; чистый
  `AnalysisResultAssembler` единым преобразованием собирает принятую задачу и
  `Stage3Terminal`, а узкий `ResultFinalizationService` повторно валидирует
  результат, применяет `include_raw_metrics` к отделённой проекции и сохраняет её
  существующим `JsonFileResultRepository`. Репозиторий использует
  детерминированный UTF-8 JSON, атомарную замену из того же каталога с
  `flush`/`fsync`, безопасную границу идентификатора и символических ссылок и
  безопасное отображение ошибок файловой системы. Рабочая композиция использует
  один зафиксированный снимок конфигурации для `config_snapshot_id` и
  `application_version`; каталог результатов создаётся лениво.
  `atomic_write=false` и `store_original_name=false` отклоняются конфигурацией.
  Новые зависимости не добавлены; асинхронный API и WebUI с HTTP Basic остаются
  задачей Stage 8 Macro 2.

- **[Stage 7/Increment 3] Stage 7 подключён к рабочему контуру выполнения;
  Increment 3 реализован.** После авторитетной публикации Stage 6 рабочий
  исполнитель повторно читает независимо восстановленные `AnalyzerResult[]` и
  `Finding[]`, переходит в
  `RUNNING / RISK_ASSESSMENT`, вызывает чистый `Stage7AssessmentService` с
  активным планом анализаторов из того же неизменяемого снимка конфигурации и
  атомарно публикует `AnalysisCompleteness`, `RiskAssessment` и `Recommendation`
  до возврата основного результата выполнения и начала очистки. `complete`
  завершается как `COMPLETED`, а `partial` и `insufficient` — как `PARTIAL`;
  внутренний сбой безопасно завершается как `FAILED` через прежнего владельца
  очистки. Тесты рабочего контура подтвердили пустую оценку риска при
  `insufficient`, порог покрытия `0.5`, `NOT_APPLICABLE`,
  `ERROR`/`TIMEOUT`/`SKIPPED`, один вклад weak со значением `5` для
  коррелированной пары `Finding` copy-move, отсутствие `probability` и
  `critical_override`, порядок публикации и сохранность состояния Stage 7 после
  `FINISHED`. Предаудитный полный барьер качества реализации пройден:
  `1511 passed, 2 skipped`, совокупное покрытие `89.76%`, покрытие операторов
  `92.23%` (`5937/6437`), покрытие ветвей `80.01%` (`1309/1636`). Формальное
  закрытие Stage 7 ожидает независимый финальный аудит. Stage 8 остаётся
  `NOT_STARTED`; `AnalysisResult`, API/WebUI и постоянное хранение не реализованы.

- **[Stage 7/Increment 2] Добавлено отдельное авторитетное состояние и минимальный
  участок жизненного цикла.** Предназначенный только для внутреннего использования
  `Stage7TaskData` хранит канонические неизменяемые JSON-байты UTF-8 для
  `AnalysisCompleteness`, `RiskAssessment` и `Recommendation`; `TaskRegistry`
  обеспечивает однократную атомарную публикацию после `Stage6TaskData` и независимое
  чтение с повторной валидацией, доступное после `FINISHED`.
  Переходы расширены цепочкой
  `ANALYSIS → RISK_ASSESSMENT → COMPLETED | PARTIAL | FAILED / CLEANUP` и
  `PARTIAL / CLEANUP → PARTIAL / FINISHED`. `TaskExecutionOutcome.partial()`
  представляет пригодный результат без искусственного `ErrorDetail` и барьера
  безопасности очистки и использует существующий механизм владения очисткой Stage 4.
  Подключение к рабочему контуру, `AnalysisResult`, постоянное хранение, API/WebUI,
  планировщик и архитектура очистки не изменены.

### 2026-09-09

### Добавлено

- **[Stage 7/Increment 1] Реализовано чистое детерминированное ядро полноты, риска и
  рекомендаций.** Новый внутренний модуль `_stage7.py` принимает точный активный
  план анализаторов, авторитетные `AnalyzerResult[]` и `Finding[]`, формирует
  контрактные `AnalysisCompleteness`, `RiskAssessment` и `Recommendation` без
  файловой системы, HTTP, хранения, планировщика или интеграции с жизненным
  циклом. Подсчёт группирует коррелированные `Finding`, не меняет
  `Finding.score_impact`, всегда оставляет `probability=null` и выдаёт стабильные
  русские объяснения и ограничения. Доверенный рабочий каталог critical-правил
  Profile B пуст; общий механизм `critical_override` проверен только точным
  тестовым правилом.

### Решение

- **[Stage 7/Политика v1] Утверждён единый пакет правил
  `score_model_v1@0.1.0`.** Алгоритм полноты использует порог `0.5`; вклады по
  `severity` равны `5/25/25`, а уровни `score` — `0..5 low`, `6..29 medium`,
  `30+ high`. Группа корреляции учитывает максимальный вклад и выбирает
  представителя по минимальному `finding_id`. Это внутренняя проектная эвристика
  без статистической валидации и без общей `probability`; отдельное публичное
  поле версии полноты не добавляется, точная конфигурация выполнения остаётся
  связана существующим `config_snapshot_id`.

### Changed

- **[AnalysisResult/schema 1.0] Уточнён контракт принятого недостаточного
  анализа.** `AnalysisStatus.PARTIAL` теперь допускает
  `completeness.status=INSUFFICIENT` только с `risk_assessment.score=null`,
  `risk_assessment.score_based_level=null` и
  `risk_assessment.final_level=null`; обычный
  `PARTIAL + completeness=PARTIAL` по-прежнему требует ненулевой риск. Это
  уточнение контракта до публикации внешнего API без повышения `schema_version`;
  семантика `REJECTED` и `FAILED` не изменена.
- **[Конфигурация/schema 1.0] Зафиксированы значения Stage 7 по умолчанию и
  инварианты.** В `severity_scores` добавлен `critical=25`, значения `thresholds`
  изменены на `5/29`, а модели отклоняют пустые идентификаторы, неупорядоченные
  `thresholds`, неположительный `weak`, `significant <= weak`, пустые или
  повторные значения списка разрешённых типов и
  `mark_partial_on_analyzer_failure=false`. Новых зависимостей и альтернативной
  семантики статуса не добавлено.

- **[Stage 6/Финальное закрытие] Stage 6 формально закрыт со статусом `DONE`.**
  Финальная полная проверка качества на HEAD
  `0377185889a703aee92df6c23458a28aef1630a1` завершилась результатом
  `1438 passed, 2 skipped`: совокупное покрытие `89.78%`, покрытие операторов
  `92.27%` (`5595/6064`), покрытие ветвей `79.73%`
  (`1196/1500`) при включённом `--cov-branch`; `uv lock --check`, Ruff, mypy для
  56 исходных файлов, pre-commit, базовая проверка CLI, импорт пакета, импорт
  OpenCV 4.14.0, импорт NumPy 2.5.2 и `git diff --check` прошли. Успешная
  независимая проверка закрытия вынесла решение
  `CLOSE_STAGE6_WITH_ACCEPTED_LIMITATION`:
  `S6-AUD-001`…`S6-AUD-004` и `S6-REAUD-001` подтверждены как `CLOSED`,
  `S6-AUD-005` классифицирован как `INFO / NON_BLOCKING`, новых блокирующих
  замечаний уровня `HIGH` или `MEDIUM` нет. `S6-LIM-001` сохранён как осознанное
  `ACCEPTED_RUNTIME_LIMITATION / NON_BLOCKING`; ограничение не распространяется
  на наблюдаемые рабочие потоки, все наблюдаемые разрывы владения при запуске
  устранены. Исторический базовый набор расхождений форматтера не изменился и
  содержит 19 файлов; рабочее дерево при финальном аудите было чистым.

### Fixed

- **[Stage 6/S6-REAUD-001] Сохранено первичное исключение при завершении
  production lifespan.** Независимый аудит подтвердил устранение наблюдаемых
  разрывов владения потоками `S6-AUD-002`, но обнаружил замечание `MEDIUM`:
  вторичное исключение рабочего потока могло заменить первичный `BaseException`
  вызывающего кода. В `app.py` разделены пути с первичным исключением и без него:
  после завершённого `shutdown()` и перехода в `STOPPED` повторно поднимается тот
  же первичный объект; без него ошибка рабочего потока передаётся наружу.
  Ошибка незавершённого `shutdown()` не подавляется. `scheduler.py` и публичные
  контракты не изменены. Регрессии с реальными задачами проверяют разные объекты
  исключений, сбой `join()`, однократное ожидание потоков и очистку владения;
  `tests/test_bounded_local_execution.py`: `58 passed`. `S6-REAUD-001` исправлен,
  `S6-LIM-001` остаётся `ACCEPTED_RUNTIME_LIMITATION`, Stage 6 — `IN_PROGRESS`
  до повторной независимой проверки закрытия.

### 2026-09-08

### Added

- **[Stage 6/Increment 3] Finding formation подключена к production lifecycle.**
  После analyzer orchestration execution service сверяет публикацию, читает
  detached canonical `AnalyzerResult[]` из authoritative `TaskRegistry`, формирует
  findings и публикует отдельный `Stage6TaskData` до normal terminalization.
  Пустой `Finding[]` является успешным опубликованным состоянием, а malformed
  trusted candidate безопасно даёт task-level `internal_error` без раскрытия
  payload, exception или пути. `TaskExecutor`, `Stage5TaskData`, cleanup ownership,
  public schema и набор `ProcessingStage` не изменены.
- **[Stage 6/Production composition] Profile B активирован в рабочей сборке.**
  Production composition использует только четыре explicit trusted registrations;
  canonical config включает `image_metadata_consistency` и
  `image_copy_move_correspondence` для image, `audio_pcm_quality` для audio и
  `video_sampled_frame_quality` для video в детерминированном порядке. Generated
  end-to-end image/audio/video tests подтверждают intake, preprocessing, spawned
  workers, authoritative results, Finding formation, sibling state и terminal
  detached reads; framework analyzers остаются только тестовыми.
- **[Stage 6/Benchmark] Выполнен воспроизводимый closure benchmark 12 MP.** На
  Windows 11 / AMD64 / Intel(R) Core(TM) Ultra 7 270K Plus / 24 logical CPU /
  130427.84 MiB RAM, Python 3.12.10, OpenCV 4.14.0 и NumPy 2.5.2 три изолированных
  запуска после warm-up дали wall `0.613/0.615/0.622 s`, CPU
  `0.578/0.562/0.578 s`, max Win32 PeakWorkingSetSize `161.78 MiB`, по 5000
  keypoints/descriptors, 104 matches, 1 accepted cluster и 2 candidates.
  Conservative baseline x86-64 CPU / 16 GiB RAM / no GPU подтверждён как
  эксплуатационный ориентир одной measured machine, не как универсальная гарантия.
  Utility: `uv run python scripts/benchmark_stage6_copy_move.py`.

- **[Stage 6/Increment 2] Реализован `image_copy_move_correspondence` `1.0.0`.**
  Анализатор использует только существующее нормализованное изображение RGB/RGBA
  в PNG, а OpenCV ORB и RANSAC — как компоненты ограниченной проектной эвристики.
  Тривиальное сопоставление признака с самим собой исключается до проверки
  отношения расстояний дескрипторов, применяется пространственное разделение,
  симметричные пары приводятся к детерминированному виду, геометрическое выделение
  выполняется не более четырёх раз, а близкие дублирующие пары областей подавляются.
  Каждый принятый кластер создаёт два нормализованных bbox-кандидата с общим
  `correlation_group`; максимум — 5 000 ключевых точек, 4 кластера и 8 кандидатов.
- **[Stage 6/Dependencies] Подтверждены запланированные версии
  `opencv-python-headless==4.14.0.94` и `numpy==2.5.2`.** Windows / Python 3.12 / uv
  проверка подтвердила импорт, фактические версии, извлечение ORB-дескрипторов и
  оценку аффинной модели RANSAC без исправления зависимостей. OpenCV работает
  только на CPU, с отключённым OpenCL и одним потоком библиотеки для
  детерминированного поведения MVP.
- **[Stage 6/Fixtures] Добавлены детерминированные фикстуры соответствия областей
  изображения.** Синтетическая точная копия, однородный и уникальный отрицательные
  примеры, случаи с недостаточными или полностью прозрачными признаками, границы
  применимости по размеру, ограничения настроек и ресурсов, проверка ложного
  срабатывания, повторяемость идентичности и настоящий транспорт через порождённый
  рабочий процесс закрепляют семантику слабого наблюдения без утверждения о подделке.

### Changed

- **[Stage 6/Status] Increment 3 и полный implementation barrier завершены.**
  Реализация Stage 6 complete, но этап остаётся `IN_PROGRESS` до отдельного
  independent final audit / closure; audit PASS этой записью не утверждается.
  Финальный barrier: `1389 passed, 2 skipped`, combined coverage `89.55%`,
  statement coverage `92.03%`, branch coverage `79.52%`; uv lock, Ruff, mypy,
  pre-commit и CLI/import smoke прошли. Состав исторических 19 formatter
  discrepancies не изменён, новые и затронутые файлы format-clean.
- **[Stage 6/Audit status] Уточнён статус ремедиации замечаний.**
  `S6-AUD-001`, `S6-AUD-003` и `S6-AUD-004` закрыты. Повторный closure re-audit
  обнаружил, что прежняя правка `S6-AUD-002` не покрывала исключение после
  завершения launch loop; `S6-AUD-002: REMEDIATED`, но этап остаётся
  `IN_PROGRESS` до повторной независимой проверки закрытия. Исторический полный
  барьер `1401 passed, 2 skipped` не считается доказательством закрытия этого
  нового regression path.
- **[Stage 6/S6-LIM-001] Принята неоднозначность прерывания до подтверждения
  `Thread.start()` в CPython.** Публичный API `threading` не позволяет отличить
  ещё не созданный нативный поток от созданного до публикации `_started`/`ident`;
  отдельная pre-ack неоднозначность имеет статус `ACCEPTED_RUNTIME_LIMITATION` и
  не блокирует закрытие Stage 6. После неудачного старта планировщик отклоняет новые
  передачи задач, а поздно подтвердивший старт рабочий поток завершается без их
  исполнения. Усложнение архитектуры, глобальная для процесса отсрочка сигналов,
  приватные глобальные объекты CPython, daemon-потоки и основанные на времени
  догадки не вводятся.

### Fixed

- **[Stage 6/S6-AUD-001] Введено жёсткое ограничение признаков ORB до
  сопоставления.** Связанные пары keypoint/descriptor канонически упорядочиваются
  и обрезаются до `max_keypoints`; нагрузочная фикстура подтвердила переход от
  `5687` исходных к `5000` сохранённых пар, а публикуемые счётчики, вход
  `BFMatcher` и результат остаются ограниченными.
- **[Stage 6/S6-AUD-002] Выполнена ремедиация post-loop startup ownership gap
  планировщика.** Прежняя `try/except/else` покрывала только launch loop и могла
  потерять все уже запущенные workers при прерывании до публикации ownership.
  Теперь startup attempts, публикация полного `_threads`, переход в `RUNNING` и
  notify находятся под одной failure-cleanup boundary; handler учитывает как уже
  опубликованный ownership, так и все наблюдаемо запущенные attempted threads,
  публикует terminating state, выполняет explicit `join()` и только затем очищает
  ownership. Exact `KeyboardInterrupt`/`SystemExit` сохраняется, обычное
  `Exception` остаётся `SchedulerStateError`; `S6-LIM-001` ограничен только
  настоящим CPython native-created-before-ack окном. Production lifespan теперь
  включает `scheduler.start()` в cleanup boundary: успешный startup передаёт ему
  ownership до `yield`, а interruption сразу после возврата `start()` и уже
  начавшийся worker-driven shutdown завершаются штатным `scheduler.shutdown()`;
  failed-start cleanup не маскируется повторным lifecycle error. Stage 6 остаётся
  `IN_PROGRESS` до closure re-audit.
- **[Stage 6/S6-AUD-003] Исправлен приоритет размеров EXIF.**
  `PixelXDimension`/`PixelYDimension` во внешнем или вложенном Exif IFD имеют
  приоритет над `ImageWidth`/`ImageLength`; присутствующий некорректный основной
  тег не скрывается резервным и не создаёт необоснованный `Finding`.
- **[Stage 6/S6-AUD-004] Подавление пар по IoU сделано инвариантным к порядку
  областей.** При прежнем внутреннем пороге `0.5` проверяются оба порядка
  неупорядоченной пары областей — прямой и перекрёстный; дублирующий
  геометрический кластер подавляется, отдельные пары сохраняются.

### 2026-09-07

### Decision

- **[Stage 6/Increment 0] Приняты Profile B и provenance policy перед
  реализацией реальных analyzers.** Profile B содержит
  `image_metadata_consistency`, `audio_pcm_quality`,
  `video_sampled_frame_quality` и `image_copy_move_correspondence` версии
  `1.0.0`; MVP остаётся CPU-only без ML, model weights, PyTorch, CUDA и без
  audio/video content detection. Первоначальные findings имеют только
  `severity=weak`, nullable score-поля остаются `null`, critical override
  запрещён, а deterministic thresholds не получают статистической или
  вероятностной интерпретации. Нормализованные `Finding[]` принадлежат отдельному
  sibling Stage 6 task state и не расширяют `Stage5TaskData`.
- **[Stage 6/Dependencies, fixtures и provenance] Зафиксированы воспроизводимые
  prerequisites реализации.** Для copy-move analyzer запланированы
  `opencv-python-headless==4.14.0.94` и `numpy==2.5.2` с обязательным Increment 2
  smoke gate и возможностью только dependency correction при несовместимых
  wheels; остальные analyzers не требуют новых runtime dependencies. Fixtures
  создаются детерминированно для positive, negative, false-positive/challenge и
  boundary/not-applicable случаев без заявления validation dataset. Новый
  канонический `REFERENCES.md` разделяет происхождение метода и реализации по
  правилу NO PROVENANCE — NO ANALYZER; текущий development/reference computer
  допустим для benchmark, но не является deployment requirement,
  предварительный ориентир — x86-64 CPU и 16 GiB RAM без GPU, а окончательные
  требования определяются closure benchmark.
- **[Stage 6/Finding identity] Утверждён content-addressed `finding_id` v1.** ID
  использует полный lowercase SHA-256 канонической identity projection из
  analyzer identity/version, group, type, localization, correlation group и
  deterministic duplicate ordinal. Текст description, severity/downstream score
  policy, evidence refs и `analysis_id` в hash не входят; точное правило
  зафиксировано в `CONTRACTS.md` §9.5.

### Added

- **[Stage 6/Increment 1] Реализован первый real analyzer → Finding vertical
  slice без новых runtime dependencies.** Trusted catalog получил
  `image_metadata_consistency`, `audio_pcm_quality` и
  `video_sampled_frame_quality` версии `1.0.0`; реализации используют controlled
  original image source, canonical PCM WAV/audio fragments и существующие
  sampled-frame artifacts соответственно. Image analyzer публикует только
  bounded factual metadata-presence/dimension metrics, audio analyzer потоково
  считает interleaved sample-level signed16 metrics: абсолютная амплитуда
  нормализуется как `abs(sample) / 32768`, digital silence означает только
  `sample == 0`, а full scale — только `sample in {-32768, 32767}`; применяется
  threshold `full_scale_sample_ratio >= 0.001`. Video
  analyzer сравнивает decoded pixels соседних samples и формирует repetition
  finding только для run из трёх и более кадров.
- **[Stage 6/Increment 1] Добавлены private typed candidates, deterministic
  conversion и immutable sibling state.** Transport candidates повторно
  валидируются discriminated Pydantic-моделями; первоначальные `Finding` сохраняют
  analyzer identity/version, имеют только `severity=weak`, nullable score-поля и
  выключенный critical override. `finding_id` является полным content-addressed
  SHA-256 канонической identity projection с deterministic duplicate ordinal и не
  зависит от worker completion order или несвязанных findings. Authoritative
  `Stage6TaskData` хранит только canonical immutable bytes, а чтение через
  `TaskRegistry` возвращает detached `Finding`; смысл `Stage5TaskData` не изменён.

### Changed

- **[Roadmap/Stage 5] Этап 5 официально закрыт.** Remediation завершена;
  final barrier и focused closure audit прошли со статусом `PASS`, а Architecture
  Truth Review рекомендовал `CLOSE_STAGE5_UNCHANGED` и не потребовал изменения
  архитектуры. Stage 5 переведён в `DONE`, следующим этапом является Stage 6.

### Fixed

- **[Stage 5/Исправления финального аудита R6] Закрыты `S5-RERUN-001` и `S5-RERUN-002`.** Нормализация APNG пропускает отдельный default image и сохраняет первый реальный animation frame, не меняя семантику других animated formats и factual `frame_count`. PNG transparency из RGB, grayscale и palette `tRNS` материализуется в RGBA-пиксели до очистки `.info`; normalized artifact не переносит raw `tRNS`, EXIF, XMP или ICC, а обычный RGB остаётся RGB. Focused closure rerun финального аудита ожидает выполнения.

- **[Stage 5/Исправления финального аудита R5] Устранён оставшийся путь прерывания `S5-AUD-001`.** После запуска worker/subprocess прерывания проходят ограниченную последовательность stop/reap; исходные `KeyboardInterrupt`, `SystemExit` и другие `BaseException` сохраняются. Неподтверждённый reap передаёт существующий барьер безопасности очистки R1 до Stage 4 и запрещает cleanup/release/FINISHED до успешного восстановления; очистка выполняется однократно. Приоритет безопасности завершения процесса из R2 сохранён. Целевые проверки: 343 passed, 1 skipped; полный набор проверок ожидает R6, замечания аудита изображений и повторный финальный аудит остаются невыполненными.

### 2026-09-05

### Fixed

- **[Stage 5/Исправления финального аудита R4] Закрыты `S5-AUD-009` и `S5-AUD-012`.** После `ERROR`/`TIMEOUT` при `continue_if_analyzer_fails=false` оставшиеся включённые анализаторы публикуются как `SKIPPED` в порядке конфигурации без запуска рабочих процессов. Авторитетные результаты хранятся в неизменяемых канонических байтах через сериализатор и предел R2; внутреннее чтение возвращает отделённые модели, сохраняющие факты при последующих мутациях и завершении задачи. Полная проверка: 1236 passed, 2 skipped, coverage 90% (89,69% при точности до сотых); повторный финальный аудит ожидает выполнения.

- **[Stage 5/Исправления финального аудита R3] Закрыты `S5-AUD-007`, `S5-AUD-008` и `S5-AUD-010`.** До резервирования артефактов отклоняются компоненты с завершающими точками/пробелами и дубликаты канонической цели в Windows без учёта регистра. Нормализованный PNG очищен от исходных EXIF/XMP/ICC при сохранении ориентации, пикселей и фактических параметров. Поле `normalize_for_analysis` сохранено; `false` отклоняется при проверке конфигурации, успешная ветка без нормализованного артефакта удалена. Регистрация до записи, очистка и ограничения R2 сохранены. Полная проверка: 1218 passed, 2 skipped, coverage 90% (89,63% без округления); R4 и повторный финальный аудит ожидают выполнения.

- **[Stage 5/Исправления финального аудита R2] Закрыты `S5-AUD-003`, `S5-AUD-004`, `S5-AUD-005`, `S5-AUD-006` и `S5-AUD-011`.** Единый неизменяемый снимок конфигурации связывает задачу, предварительную обработку, план анализаторов, сервис выполнения и бюджет созданных артефактов; общий предел количества 256 проверяется производителем, `PreparedMedia` и транспортом рабочего процесса, а совокупный физический размер созданных артефактов потоково ограничен существующими побайтовыми пределами для каждого типа медиа, с предварительной оценкой PCM-аудио и сохранением обязанности очистки. Рабочий процесс получает ограниченную `_AnalyzerFileFacts` без предназначенного только для отображения `original_name`; канонический `AnalyzerResult` Stage 5 ограничен вычисленным размером полезной нагрузки 65 509 байт и повторно проверяется до авторитетной публикации. Передача вывода напрямую в приёмник сохраняет барьер R1 `terminate`/`kill`/`reap` и не накапливает полностью декодированное медиа в памяти Python. Полная проверка: 1192 passed, 2 skipped, coverage 90%; R3/R4 и повторный финальный аудит остаются невыполненными.

### 2026-09-04

### Added

- **[Stage 5/Increment 5] Завершена функциональная интеграция производственного жизненного цикла Stage 4 → Stage 5.** Внутренний `Stage5ExecutionService` сохранил контракт `TaskExecutor.execute(task)`, добавил авторитетную публикацию `PreparedMedia` и упорядоченных `AnalyzerResult` в `Stage5TaskData`, нормативный переход `PREPROCESSING → ANALYSIS` и единый monotonic deadline с ограничением операций preprocessing и analyzer timeout по остаточному бюджету. Требования к создаваемым по запросу представлениям выводятся только из активного analyzer plan без проверки analyzer IDs; отдельные `ERROR`/`TIMEOUT` остаются результатами, а фатальная инфраструктурная ошибка и общий timeout используют `FAILED`. Ответственность за terminal settlement, cleanup и source release остаётся у Stage 4; файловая и процессная работа выполняется вне global registry lock. Полный barrier: 1143 passed, 2 skipped, coverage 90%; следующий шаг — отдельный read-only финальный аудит Stage 5.

### Fixed

- **[Stage 5/Исправления финального аудита R1] Закрыты `S5-AUD-001` и `S5-AUD-002`.** Если завершение рабочего процесса анализатора или дочернего процесса FFmpeg не подтверждено, внутренний барьер безопасности очистки сохраняется в существующем `TerminalSettlement`: пока ограниченная по времени проверка вне блокировки реестра не завершилась успешно, задача остаётся `FAILED / CLEANUP` без физической очистки, освобождения исходного файла и `FINISHED`; `Exception` из `try_confirm_safe()` также считается отсутствием подтверждения. Последующее восстановление ровно один раз выполняет штатную очистку. Закрытая для записи оболочка потока внутри рабочего процесса анализатора классифицирует ошибки операций `open()`/`read()`/`seek()`/`tell()`/итерации/`close()` контролируемого исходного файла или артефакта как инфраструктурный `WORKER_ERROR`, сохраняя `OSError` из логики анализатора как канонический `ERROR` без раскрытия пути или исходных сведений ОС. Проверка: 1159 passed, 2 skipped, coverage 90%.

### 2026-09-03

### Added

- **[Stage 5/Increment 4] Реализованы внутренние analyzer registry и sequential orchestration с hard spawned-process timeout.** Registry fail-fast проверяет registration identity/media binding, duplicate и unknown enabled IDs, точный порядок per-media `enabled`, analyzer-specific typed bounded settings и равенство legacy `analyzers.defaults.continue_on_error` с authoritative `error_handling.continue_if_analyzer_fails`. Каждый запущенный analyzer разрешается только через закрытый trusted worker catalog и выполняется в отдельном explicit-spawn process; на поддерживаемых normal completion/timeout ветках capability callbacks остаются активны до подтверждённого завершения worker, private picklable request не содержит parent capabilities или media bytes, а bounded JSON IPC не возвращает traceback, внутренний physical path или raw exception. `ERROR`/`TIMEOUT` соблюдают continue policy, normal `TIMEOUT` публикуется только после подтверждённого terminate/kill/reap, unreapable worker является fatal infrastructure failure. Internal fake analyzers покрывают image/audio/video, non-applicable, exception, serialization, crash и hang без score/findings, новых artifacts и default-config activation. Полный barrier: 1121 passed, 2 skipped, coverage 90%; следующий шаг — Stage 5 Increment 5.

- **[Stage 5/Increment 3] Реализован внутренний слой предобработки image/audio/video.** `ImagePreprocessor` создаёт PNG первого отображаемого кадра без resize, применяет EXIF orientation, сохраняет фактическое число кадров и предупреждает об ограничении multi-frame представления; `AudioPreprocessor` потоково создаёт PCM s16le WAV, детерминированные фактические фрагменты без дополнения тишиной и спектрограмму только при одновременном разрешении конфигурации и явном требовании; `VideoPreprocessor` создаёт ограниченный набор периодических representative PNG-кадров и lossless FLAC-аудиодорожку только при наличии audio и явном требовании. Детерминированный dispatcher выбирает реализацию только по проверенному `MediaType`; каждый создаваемый файл регистрируется до физического создания и возвращается через непрозрачную ссылку без раскрытия путей. Полный barrier: 1062 passed, 2 skipped, coverage 91%; следующий шаг — Stage 5 Increment 4.

- **[Stage 5/Increment 2] Реализован private shared bounded subprocess primitive и выполнена parity migration Stage 3.** Primitive принимает только application-built argv, использует `shell=False`, disabled stdin, explicit trusted cwd, discard либо hard-bounded stdout и возвращает timeout/output-limit только после подтверждённого stop/reap; unsafe process details не попадают в ошибки. `FFmpegMediaInspector` переведён на эту boundary с сохранением ffprobe/ffmpeg arguments, лимитов и rejected/failed mappings. Cross-platform regression-тесты подтверждают literal shell metacharacters, cwd, non-zero/start/read/wait failures, timeout, output bounding и отсутствие живого reader после возврата. Полный barrier: 1035 passed, 2 skipped, coverage 91%; следующий шаг — Stage 5 Increment 3.

### 2026-09-02

### Decision

- **[Stage 5/Architecture] Stage 5 PLAN принят с owner clarifications и нормативно зафиксирован до implementation.** Internal prepared models и private worker transport не раскрывают physical paths наружу; artifacts регистрируются до создания и остаются в Stage 4 cleanup lifecycle; analyzers выполняются последовательно в spawned workers с normal `TIMEOUT` только после confirmed stop/reap; общий processing budget является monotonic и начинается на входе `Stage5ExecutionService.execute(task)`. Production code, external schema `1.0` и закрытая Stage 4 architecture не изменялись; Stage 5 остаётся `NOT_STARTED`, next action — Stage 5 Increment 1: internal models + source/artifact capability boundary.

### Added

- **[Stage 5/Increment 1] Реализована внутренняя source/artifact capability boundary и immutable prepared state.** `PreparedSourceRef` делегирует controlled read и trusted local-path callback принятому `AcceptedSource` без cleanup/transfer/path API; `WorkspaceArtifactRegistry.register()` теперь возвращает registry-owned opaque ref и резервирует cleanup obligation до physical create/write, запрещая duplicate target и использование foreign/completed ref. Private `PreparedArtifact`, `PreparedMedia` и скрытый от `TaskSnapshot` `Stage5TaskData` добавлены без public export, schema/config/dependency expansion, preprocessing logic, analyzer execution или отдельной cleanup subsystem. Полный barrier: 1006 passed, 2 skipped, coverage 90%; следующий шаг — Stage 5 Increment 2.

### 2026-08-31

### Changed

- **[Stage 4/Final closure] Stage 4 формально закрыт со статусом `DONE` по результатам independent final audit rerun5 = `PASS`.** Все historical findings `S4-AUD-001`, `S4-RERUN-001`, `S4-RERUN2-001`, `S4-RERUN3-001` и `S4-RERUN4-001` независимо подтверждены как `CLOSED`; новых production defects и post-architecture findings не обнаружено. Финальный barrier: 994 passed, 2 skipped, coverage 91%; Stage 5 ещё не начат.

### Fixed

- **[Stage 4/S4-RERUN4-001] Устранено выполнение janitor/filesystem callbacks под global `TaskRegistry` lock.** `cleanup_if_inactive()` теперь выполняет two-phase coordination: атомарно проверяет inactive eligibility и выдаёт exactly-one cleanup claim под коротким registry lock, запускает workspace/quarantine callback без него и exception-safe освобождает claim после success, factual failure, ordinary `Exception` или `BaseException`. Same-analysis registration остаётся запрещённой на время physical cleanup, duplicate sweep не получает второго owner, а операции unrelated analysis продолжают обслуживаться; known `AcceptedSource` quarantine capability, orphan path, janitor `_sweep_lock` и terminal architecture сохранены. Локальная проверка: 994 passed, 2 skipped, coverage 91%, Ruff PASS, mypy PASS, poe PASS, pre-commit PASS, CLI PASS, diff check PASS. Stage 4 остаётся `IN_PROGRESS`; следующее действие — свежий независимый Stage 4 final audit.
- **[Stage 4/S4-RERUN3-001] Выполнена cohesive remediation terminal lifecycle.** Один shared `AuthoritativeLifecycleClock` теперь является authoritative domain Stage 3/4, а structural raw `Clock` служит только source of samples: strict UTC/non-regression validation сохраняется, после valid anchor ordinary invalid samples продолжаются по monotonic elapsed без process-wall fallback и hidden `max()` repair, а initial no-anchor failure не фабрикует регистрацию или maintenance time. Minimal internal `TerminalSettlement` создаётся до cleanup side effects, сохраняет factual progress до `FACT_READY` и позволяет `Stage4TaskProcessor` повторить только atomic terminal publication без повторного filesystem workflow. `finished_at` зафиксирован как post-cleanup terminal event с invariant `task.finished_at == cleanup.finished_at`; historical S4-AUD-001, S4-RERUN-001 и S4-RERUN2-001 regressions сохранены. External schema `1.0`, config, dependencies и durable recovery не изменены. Локальная проверка: 989 passed, 2 skipped, coverage 91%, Ruff PASS, mypy PASS, poe PASS, pre-commit PASS, CLI PASS, diff check PASS. Stage 4 остаётся `IN_PROGRESS`; следующее действие — повторный независимый final audit.

### Changed

- **[Stage 4/Terminal time semantics] Прежний process-wall UTC fallback S4-RERUN-001 заменён accepted architecture `AuthoritativeLifecycleClock + TerminalSettlement`.** Причина: wall clock после physical cleanup мог быть раньше уже authoritative lifecycle timestamps или вернуть invalid form. Влияние: raw clock degradation больше не меняет primary/cleanup outcome и не оставляет task в stable active `CLEANUP`; terminal facts сохраняются до успешной strict registry publication.

### 2026-08-15

### Fixed

- **[Stage 4/S4-RERUN2-001] Усилены authoritative lifecycle timestamp invariants Stage 4.** На registry-границах добавлена каноническая UTC validation и chronology validation для `queued_at`, `started_at` и terminal `finished_at`: `created_at <= queued_at`, для executed-task — `created_at <= queued_at <= started_at <= finished_at`, для confirmed never-started task — `created_at <= queued_at <= finished_at` при `started_at = None`. Invalid `queued_at` отклоняется до authoritative mutation с прежним pre-confirm rollback, invalid `started_at` отклоняется pre-mutation и после confirmed Stage 4 ownership безопасно завершается через narrow internal `TimestampValidationError` без маскировки unrelated `LifecycleStateError`; terminal timestamp validation остаётся pre-mutation, atomic cleanup + `FINISHED` semantics S4-RERUN-001 и cleanup-once behavior сохранены. Deterministic non-UTC regressions больше не зависят от host timezone. Локальная проверка: 959 passed, 2 skipped, coverage 91%, Ruff PASS, mypy PASS, poe PASS, pre-commit PASS, CLI PASS, diff check PASS. Stage 4 остаётся `IN_PROGRESS` до повторного независимого final audit.
- **[Stage 4/S4-RERUN-001] Исключена незавершимая active task при сбое terminal clock после physical cleanup.** Отсутствующий post-cleanup timestamp восстанавливается внутренним timezone-aware UTC fallback без повторной очистки и изменения factual primary/cleanup outcomes, после чего cleanup fact и переход `CLEANUP → FINISHED` применяются одной atomic registry operation; `S4-AUD-001` независимо подтверждён закрытым, Stage 4 остаётся `IN_PROGRESS` до повторного независимого final audit.
- **[Stage 4/S4-AUD-001] Исправлена truthfulness ownership после quarantine.** `AcceptedSource` сохраняет controlled read до release и может удалить свой canonical quarantine resource с idempotent переходом в `released`; janitor TTL recovery синхронизирует тот же live ownership state, а orphan quarantine entries по-прежнему удаляются безопасно напрямую. Persistent regressions покрывают direct cleanup, successful/failed known-resource TTL recovery, orphan recovery, collision и move failure; Stage 4 остаётся `IN_PROGRESS` до повторного независимого final audit.

### Added

- **[Stage 4/Cleanup recovery] Реализован третий и последний functional increment Stage 4.** Единый post-handoff cleanup выполняет initial attempt и configured immediate retries с factual `completed`/`partial`/`failed` без изменения primary task status, после exhaustion опционально перемещает controlled workspace в sibling quarantine без overwrite, а deterministic startup/post-terminal/shutdown sweeps обслуживают workspace и quarantine TTL. Authoritative `TaskRegistry` coordination исключает active tasks и закрывает registration-vs-cleanup race; suspicious direct entries и symlinks не считаются trusted workspaces. Durable recovery metadata, background daemon, Stage 9 TOCTOU redesign, `AnalysisResult` и persistence не добавлены; Stage 4 остаётся `IN_PROGRESS` до независимого final audit.
- **[Stage 4/Bounded local execution] Реализован второй functional increment Stage 4.** Explicit local scheduler использует bounded FIFO queue и отдельный configured worker pool для каждого canonical `MediaType`; provisional queue reservation становится dispatchable только последним receiver commit step, поэтому worker не может выполнить rollback-capable handoff. Authoritative registry сериализует exactly-once claim, terminalization и cleanup; ordinary task failure изолирован, drain/non-drain shutdown сохраняет Stage 4 ownership confirmed tasks, pending non-drain tasks завершаются безопасным `failed` без ложного `started_at`, а running tasks заканчивают текущую работу. Pending capacity детерминированно равна соответствующему `max_parallel_tasks` без нового config field. Сохраняется одна immediate cleanup attempt; retries, TTL, quarantine, janitor, `AnalysisResult` и persistence не добавлены.
- **[Stage 4/Managed task lifecycle] Реализован первый functional increment Stage 4.** Успешный `Stage3Accepted` теперь проходит defensive identity validation, truthful `AnalysisContext`/internal task creation, authoritative in-process registry reservation, canonical media routing и deterministic FIFO enqueue с logical handoff commit; explicit `run_next` выполняет injected test executor, сохраняет primary `completed`/`failed`, делает одну immediate post-handoff cleanup attempt и возвращает безопасный terminal snapshot. Provisional failures откатывают Stage 4 state и оставляют cleanup Stage 3; `AnalysisResult`, `ResultRepository.save()`, concurrency и cleanup recovery не добавлены.

### 2026-08-13

### Decision

- **[Stage 4/Lifecycle and cleanup contracts] Принята minimal deterministic local policy и зафиксирована граница первого Stage 4 lifecycle.** `cleanup_retries` означает initial attempt плюс настроенные immediate retries; optional quarantine, workspace/quarantine TTL и deterministic sweeps не очищают active/non-terminal `TaskRegistry` tasks и не вводят durable metadata repository. Stage 4 receiver подтверждает ownership только после identity/context validation, registry reservation, canonical route resolution и successful enqueue; отсутствующий binding `IMAGE`/`AUDIO`/`VIDEO` является internal receiver failure с rollback и Stage 3 cleanup, а не `rejected`. Живое состояние принадлежит typed in-process `TaskRegistry`; Stage 4 не создаёт `AnalysisResult`, не вызывает `ResultRepository.save()` и не фабрикует later-stage facts. Реализация разделена на managed accepted task lifecycle, bounded local execution lifecycle и cleanup recovery с отдельным final audit; запись фиксирует решения, а не их реализацию. External schema `1.0`, existing models/enums, config fields, dependencies, persistence architecture и Stage 3 contract shape/redesign не изменены.

### Fixed

- **[Stage 3/Audit] Исправлены два finding повторного финального аудита.** `Stage3Terminal` теперь отклоняет противоречия между terminal status, factual validation и отдельным validated descriptor; сбой чтения application-owned ffprobe stdout pipe классифицируется как безопасная infrastructure failure с cleanup/reaping, отдельно от нормативного output overflow. Внешние контракты и schema version не изменены.

### Changed

- **[Stage 3/Final audit] Финальная независимая проверка Stage 3 завершена с `PASS`.** Все completion criteria и полный quality barrier прошли; все пять прежних audit findings (`S3-AUD-001`–`S3-AUD-003`, `S3-RERUN-001`, `S3-RERUN-002`) независимо перепроверены. Stage 3 закрыт; следующее действие — планирование Stage 4 без перевода Stage 4 в `IN_PROGRESS`.
- **[Stage 3/Lifecycle] Реализован единый adapter-neutral intake lifecycle.** `FileIntakeService` связывает регистрацию, bounded intake и primary validation, возвращает `Stage3Accepted` после move-style ownership handoff либо factual `Stage3Terminal` с безопасным `rejected`/`failed` и одной pre-handoff cleanup attempt; primary и cleanup failures сохраняются раздельно. Функциональные критерии Stage 3 реализованы, окончательный статус остаётся `IN_PROGRESS` до отдельного final audit.
- **[Stage 3/Contracts] Зафиксирован внутренний application boundary `Stage3Outcome = Stage3Accepted | Stage3Terminal`.** Stage 3 не фабрикует `AnalysisResult`: pre-registration failure является безопасным typed exception, cleanup равен `null` только при отсутствии временного resource, primary `rejected`/`failed` сохраняется при cleanup failure, а accepted source передаётся move-style handoff; после последнего functional increment Stage 3 проходит отдельный final audit до статуса `DONE`. Внешняя schema `1.0`, Stage 2 models и enums не изменены.
- **[Stage 3/Primary validation] Реализована первичная проверка controlled source
  по канонической matrix 12 MVP-форматов.** Pillow выполняет полный image decode,
  системные FFmpeg/ffprobe — bounded probe/decode audio/video; exact per-media
  limits и рассчитанный intake SHA-256 переиспользуются без cleanup или раскрытия
  внутреннего path. Pillow добавлен как production dependency, FFmpeg/ffprobe
  проверяются при startup, а Windows binary intake сохраняет байты без newline-
  преобразования. Stage 2 domain/schema не изменены.
- **[Stage 3/4 boundary] Безопасный intake оформлен как законченный use case с
  минимальным временным владением input в Stage 3.** Зафиксированы обязательное
  расширение MVP и `missing_extension`, допустимый nullable declared MIME,
  нормативный MVP allowlist image/audio/video, двухфазные size limits с
  фактическим измерением, safe-read профиль по модальности, opaque ownership
  handoff и различие ожидаемого `rejected` от системного `failed`. Причина —
  исключить одноразовую Stage 3 buffering architecture. Влияние: Stage 3
  завершается accepted handoff либо terminal cleanup, а Stage 4 начинает
  дальнейший lifecycle уже с принятым controlled source.

### 2026-08-12

### Added

- **[Contracts/Storage/Core] Утверждён и реализован завершающий функциональный инкремент Этапа 2.** Добавлены минимальный безопасный `AnalysisResultSummary`, детерминированный best-effort `list_recent` с полной валидацией и identity-инвариантом filename/payload, полный `ResultRepository`, UUID4-генератор непрозрачных `analysis_id` и инъецируемый UTC clock; контракт, безопасные failure semantics и структурные Protocol закреплены тестами. Этап 2 остаётся `IN_PROGRESS` до отдельного финального аудита.
- **[Storage/Security] Реализован безопасный файловый core репозитория результатов.** `JsonFileResultRepository` атомарно сохраняет Pydantic-сериализованный UTF-8 JSON через временный файл в каталоге результатов и `os.replace`, строит target только из безопасного непрозрачного `analysis_id`, повторно валидирует чтение как `AnalysisResult` и скрывает содержимое повреждённых данных; `save/get/exists` и failure semantics закреплены тестами. Канонический `list_recent` оставлен незавершённым без догадок, поскольку `AnalysisResultSummary` и признак сортировки не определены в `CONTRACTS.md`.
- **[Domain/Contracts] Завершён контракт итогового доменного результата схемы `1.0`.** Добавлены строгие Pydantic v2-модели `RiskAssessment`, `Recommendation`, `CleanupResult`, типизированный `processing` и `AnalysisResult`; зафиксированы UTC/`Z`, канонические действия, обязательные основания probability и critical override, а также структурные правила `partial`, `rejected`, `failed` и недостаточной полноты без реализации открытых алгоритмов риска, рекомендации или очистки.
- **[Domain/Contracts] Реализованы `AnalyzerResult`, `Finding`, четыре канонических вида `Localization` и `AnalysisCompleteness`.** Все контрактные поля остаются обязательными, произвольные результаты анализатора ограничены JSON-совместимыми структурами, временные отметки принимают только UTC и сериализуются с `Z`, локализация представлена discriminated union, а полнота хранит объявленные значения без преждевременного вычисления открытого алгоритма; инварианты, публичные импорты и JSON round-trip закреплены доменными тестами, следующим инкрементом остаётся `RiskAssessment`.
- **[Domain/Contracts] Реализован контракт результата первичной проверки.** Добавлены Pydantic v2-модели `ValidationResult`, `ValidationCheck` и общий `ErrorDetail`: обязательные поля результата и проверок не скрываются default-значениями, nullable `validated_file` остаётся обязательным, категории ошибок ограничены каноническим набором, произвольные стабильные коды разрешены, а `safe_details` хранит только JSON-совместимые структурированные сведения в независимом словаре. Запрет неизвестных полей, вложенная валидация, публичные импорты и JSON round-trip закреплены контрактными тестами; следующим инкрементом остаётся `AnalyzerResult`.

### Fixed

- **[Stage 3 final audit remediation] Исправлены три finding первичной проверки перед повторным независимым аудитом.** `ValidationResult` теперь runtime-проверяет канонические success/rejection invariants без изменения field/schema shape; Matroska/WebM различаются по structural bounded EBML `DocType`, а не по произвольным metadata substring; все Stage 3 FFmpeg/ffprobe subprocess получают controlled application-owned workspace `cwd`. Этап 3 остаётся `IN_PROGRESS` до повторного final audit.
- **[Stage 2 audit remediation] Устранены `S2-AUD-001`…`S2-AUD-005` перед повторным финальным аудитом.** Усилены terminal invariants `completed`/`partial`, добавлена безопасная повторная pre-save validation, запрещены non-finite JSON numbers, на всех платформах отклоняются Windows reserved result names, а запрет чтения symlink доказан deterministic-тестами; hardening против concurrent symlink substitution/TOCTOU зафиксирован незавершённой задачей безопасности Этапа 9. Этап 2 остаётся `IN_PROGRESS` до независимого повторного аудита.
- **[Stage 2 audit remediation R2] Устранены остаточные `S2-AUD-001-R1` и `S2-AUD-003-R1` перед контрольным read-only аудитом.** Для `partial` только top-level warning с содержательным после `.strip()` текстом считается объяснением ограничения; общий внутренний domain base теперь перед стандартным `model_dump_json()` проверяет актуальное mutable state, включая вложенные модели и in-place изменения JSON-структур, и отклоняет `NaN`/`Infinity` вместо скрытой сериализации в `null`. Этап 2 остаётся `IN_PROGRESS`.
- **[Roadmap/Stage 2] Этап 2 «Доменные модели и репозитории» завершён после успешного контрольного финального аудита.** Все findings `S2-AUD-001`…`S2-AUD-005`, `S2-AUD-001-R1` и `S2-AUD-003-R1` закрыты; итог аудита — PASS, BLOCKER 0, MAJOR 0, MINOR 0. Production code и tests больше не требуют изменений, Stage 2 переведён в `DONE`.

### 2026-08-02

### Added

- **[Domain/Contracts] Реализован `ValidatedFileDescriptor` с типизированными техническими параметрами.** Для image, audio и video добавлены отдельные Pydantic v2-модели, запрещающие неизвестные поля; дескриптор требует все контрактные поля, сохраняет nullable `declared_mime_type` обязательным и строго отклоняет несовпадение `MediaType` с типом вложенных параметров. Публичные импорты, отсутствие вымышленных optional-значений и JSON round-trip закреплены контрактными тестами; следующим инкрементом остаётся `ValidationResult`.
- **[Domain/Contracts] Реализована контрактная модель `InputFileDescriptor`.** Все четыре поля обязательны, включая nullable `declared_content_type`; модель запрещает неизвестные поля, сохраняет оригинальное имя без преобразований и принимает только timezone-aware UTC-время с JSON-сериализацией через суффикс `Z`. Публичный импорт, валидация и JSON round-trip закреплены контрактными тестами; следующим инкрементом остаётся проверенный файловый дескриптор с техническими параметрами.
- **[Domain/Contracts] Реализована контрактная модель `SourceContext`.** Pydantic v2-модель использует канонический `SourceChannel`, запрещает неизвестные поля, сохраняет только предусмотренные контрактом необязательные сведения об источнике и доступна прямым импортом из `fakedetector.domain`; сериализация, валидация и публичные экспорты закреплены контрактными тестами. Следующим инкрементом остаются файловые дескрипторы.

### 2026-08-01

### Added

- **[Domain/Contracts] Добавлен типизированный слой доменных перечислений Этапа 2.** Девять канонических enum из `CONTRACTS.md` реализованы через стандартный `enum.StrEnum` и доступны прямым импортом из `fakedetector.domain`; точные имена, значения, публичный `__all__`, отклонение неизвестных значений и JSON round-trip закреплены контрактными тестами. Следующим инкрементом остаётся `SourceContext`.
- **[Testing/Regression] Закрыты оставшиеся regression gaps финального аудита Этапа 1.** Pytest теперь через `subprocess.run` проверяет установленный `fakedetector --help`; help завершается до загрузки конфигурации и не запускает runtime pipeline или Uvicorn. Одиночный тест отсутствующего `external_systems` заменён параметризованной проверкой удаления каждого из 14 явно зафиксированных обязательных top-level полей `AppConfig` с безопасным `ConfigurationError`. Результат: 106 тестов прошли, итоговое branch coverage — 97%.

### Changed

- **[Roadmap/Stage 1] Этап 1 «Каркас проекта и конфигурация» официально завершён.** Повторный финальный аудит и контрольная проверка после синхронизации README прошли, все findings закрыты; итог: BLOCKER 0, MAJOR 0, MINOR 0, 106 тестов и 97% branch coverage. Официальный CLI, полный quality pipeline и real-server smoke подтверждены; код, тесты и зависимости в этом документационном инкременте не изменялись.
- **[Documentation/README] README синхронизирован с фактическим состоянием Этапа 1.** Зафиксировано наличие минимального запускаемого каркаса и добавлены официальные команды запуска, server smoke и полного quality pipeline; явно указано, что будущие бизнес-функции ещё не реализованы. Код, тесты и зависимости не изменялись.

### 2026-07-30

### Added

- **[Testing/Startup] Добавлен настоящий ограниченный server smoke через установленный console script.** Команда `uv run poe server-smoke` выбирает свободный loopback-порт, запускает `fakedetector --config <temporary-config>` отдельным процессом, проверяет bind, точный ответ `GET /health` и безопасный startup JSONL, а затем гарантированно завершает только созданный процесс. Временные конфигурация и журнал изолированы в pytest `tmp_path`; внешние `FAKEDETECTOR_` overrides исключаются из окружения subprocess. Результат: 71 тест прошёл, итоговое branch coverage — 97%.

### Fixed

- **[Configuration/Security] `token_env_var` валидируется как ASCII environment identifier по шаблону `^[A-Z_][A-Z0-9_]*$`.** Модель проверяет только имя переменной окружения; фактические секреты не читаются и не логируются. Добавлены positive и negative regression-тесты модели, безопасной ошибки, env-overlay и example config. Результат: 92 теста прошли, итоговое branch coverage — 97%.
- **[Contracts/Startup] Контракт синхронизирован с фактическим событием `application_starting`.** Уточнено, что оно записывается до `uvicorn.run()` и не является признаком HTTP readiness; код, тесты и зависимости не изменялись.
- **[Testing/Startup] Readiness polling настоящего server smoke сделан устойчивым к кратковременным reset/refused/timeout transport errors.** До общего 10-секундного deadline повторяются ошибки транспорта семейства `OSError`, процесс проверяется до каждой попытки и после transport error, а loopback-запросы обходят proxy; полученный non-200 HTTP status, неправильный JSON и payload, отличный от `{"status": "ok"}`, по-прежнему падают сразу. Добавлены regression-тест `ConnectionResetError → HTTP 200/ok` и проверки отсутствия retry для нарушений health contract. Результат: 75 тестов прошли, итоговое branch coverage — 97%.
- **[Startup] Невыполнимый критерий `uv run uvicorn <app>` заменён официальной точкой запуска `uv run fakedetector --config config/config.example.yaml`.** Причина: приложение не публикует module-level ASGI-объект и создаётся только после загрузки YAML/env, подготовки runtime и логирования. Влияние: единственным владельцем startup pipeline остаётся `fakedetector.main:main`, без дублирующей factory или скрытой загрузки конфигурации.

### 2026-07-29

### Fixed

- **[Logging] Реализована фактическая size-based ротация JSONL-журнала.** `FileHandler` заменён на стандартный `RotatingFileHandler`, а `maxBytes` и `backupCount` берутся из `LoggingConfig`; одинаковая повторная конфигурация не дублирует собственный handler, изменение пути или параметров ротации закрывает и корректно заменяет его с сохранением сторонних handlers. Реальный rollover и ограничение числа backup-файлов подтверждены regression-тестом, безопасная `LoggingSetupError` сохранена. Результат: 69 тестов прошли, итоговое branch coverage — 97%.
- **[Logging/Security] Устранена небезопасная инициализация стартового журналирования.** `logging.level` валидируется до runtime, а ошибки подготовки и открытия собственного log handler преобразуются в безопасную `LoggingSetupError`; CLI возвращает код 4, stderr не раскрывает исходное значение, путь или системные подробности, и Uvicorn не запускается. Результат: 64 теста прошли, итоговое branch coverage — 96%.

### Decision

- **[Configuration] Для MVP зафиксирован стек PyYAML + Pydantic v2 `BaseModel` + собственный env-overlay FakeDetector.** `pydantic-settings` исключён из обязательного стека: существующий порядок YAML → environment → validation и безопасная модель ошибок сохранены. Документация синхронизирована с фактической реализацией; код и зависимости не изменялись.

### 2026-07-28

### Added

- **[Security] Добавлен автоматический guard для `config/config.example.yaml`.** Буквальные поля токенов, паролей и ключей запрещены, а ссылки через имена переменных окружения разрешены; проверены Git-исключения локальных `.env` и `config.yaml`. Результат: 50 тестов прошли, итоговое branch coverage — 96%.
- **[Quality] Poe the Poet 0.48.0 добавлен в dev-зависимости.** Добавлены переносимые команды `lint`, `typecheck`, `test`, `precommit`, `smoke` и последовательная полная проверка `uv run poe check`; команда успешно выполняет все проверки, 49 тестов проходят с итоговым покрытием 96%.

### 2026-07-26

### Added

- **[Quality] Добавлен `pre-commit` 4.6.1 в dev-зависимости.** Подключены проверки YAML, TOML, конфликтов, регистра имён, крупных файлов и приватных ключей, а также `ruff-check` и `uv-lock`; hooks не выполняют автоисправления. `pre-commit run --all-files` проходит успешно. `pytest` и `mypy` намеренно остаются отдельными проверками.
- **[Testing] `pytest-cov` 7.1.0 добавлен в dev-зависимости.** Обычный `uv run pytest` формирует terminal coverage report с branch coverage: 49 тестов прошли, итоговое покрытие — 96% (`339` statements, `11` missed, `48` branches, `5` partial); минимальный порог не установлен, поскольку точное значение не зафиксировано.

### 2026-07-25

### Added

- **[Logging] Добавлена безопасная настройка стартового журналирования.** Старт приложения журналируется в JSONL без конфигурационных секретов; добавлены тесты формата, идемпотентности и отсутствия утечек.
- **[Runtime] Добавлена идемпотентная инициализация необходимых runtime-каталогов.** Ошибки создания безопасно завершают запуск с кодом 3; добавлены тесты успешного и ошибочного сценариев.

### Changed

- **[Testing] HTTPX2 подтверждён как выбранная зависимость для `TestClient`.** Причина: это принятое решение текущего окружения Starlette/FastAPI. Влияние: активная документация использует название HTTPX2.
- **[Configuration] Уточнена политика обязательности конфигурации.** Обязательны `schema_version` и корневые секции; вложенные документированные `default` и `default_factory` применяются при отсутствии значения. Влияние: правило зафиксировано в `PROJECT.md` и `CONTRACTS.md`.

### Fixed

- **[Configuration] Усилена обработка malformed env-путей, non-UTF-8 YAML и цепочек `ConfigurationError`.** Причина: пользовательские значения не должны обходить проверку или попадать в диагностическую цепочку. Влияние: такие ошибки завершаются безопасным `ConfigurationError` без исходных пользовательских исключений.

---

## [Documentation Baseline 1.0] — 2026-07-24

### Added

- **[Documentation] Создан `PROJECT.md` как единый источник истины по назначению, архитектуре, стеку, ограничениям и инвариантам.** Причина: прежние документы многократно пересказывали одни и те же решения и содержали устаревшие статусы.
- **[Contracts] Создан `CONTRACTS.md` как единый владелец моделей данных, внутренних интерфейсов, ошибок, конфигурации и внешнего взаимодействия.** Влияние: агенту больше не требуется извлекать контракты из большого архивного `API.md`.
- **[Roadmap] Создан новый `ROADMAP.md`, совмещающий дорожную карту и текущее состояние.** Причина: отдельный `CURRENT_STATE.md` неизбежно дублировал бы статусы этапов.
- **[History] Создан `CHANGELOG.md` с правилами фиксации принятых изменений.** Влияние: причины решений можно восстанавливать без чтения старых чатов.

### Changed

- **[Documentation] Комплект актуальных документов сокращён до четырёх файлов:** `PROJECT.md`, `CONTRACTS.md`, `ROADMAP.md`, `CHANGELOG.md`. Архивные файлы сохраняются только для справки и не переопределяют новые решения.
- **[Sources of truth] Каждому виду информации назначен один владелец.** Архитектура принадлежит `PROJECT.md`, контракты — `CONTRACTS.md`, статус — `ROADMAP.md`, история — `CHANGELOG.md`.
- **[Roadmap] Прежняя дорожная карта из 25 мелких этапов объединена в 10 рабочих стадий MVP и отдельный блок работ после MVP.** Причина: уменьшить повторение и дать агенту проверяемые сквозные результаты.
- **[Risk] Серьёзность признака отделена от итогового уровня риска.** Используются `weak/significant/critical` для признаков и `low/medium/high` для риска.
- **[Risk] Итоговая вероятность сделана необязательной и по умолчанию равна `null`.** Причина: сумма баллов и максимальный confidence анализатора не являются статистически откалиброванной вероятностью подделки.
- **[Completeness] Полнота анализа выделена в отдельный контракт.** Влияние: сбой части анализаторов не может маскироваться под полноценный низкий риск.
- **[Storage] Зафиксирован порядок: формирование чернового результата → очистка → фиксация фактического статуса очистки → атомарное сохранение итогового JSON.**

### Security

- **[Input] Все входные файлы признаны потенциально недоверенными.** Зафиксированы проверки размера, MIME, сигнатуры, безопасного декодирования и формирования путей.
- **[Logging] Запрещено сохранять содержимое файлов, секреты, токены, извлечённые кадры и аудиофрагменты в техническом журнале.**
- **[Cleanup] Ошибка удаления не скрывается.** Допускается ограниченный карантин только для повторной очистки, а не для штатного хранения исходников.

### Decision

- **[Documentation] Отдельный `CURRENT_STATE.md` не создаётся.**
  - Причина: текущее состояние является представлением тех же этапов, что находятся в roadmap.
  - Влияние: оперативная сводка и чек-листы ведутся только в `ROADMAP.md`.
  - Миграция: не требуется.
- **[Technology] Стек первой версии признан зафиксированным.**
  - Решение: Python 3.12, uv, FastAPI, Uvicorn, Jinja2, Pydantic, YAML, локальные JSON-результаты, JSONL-логи, внутренняя очередь, pytest, Ruff и mypy.
  - Влияние: старые утверждения «стек не выбран» считаются архивными.
- **[API] Синхронный или асинхронный HTTP-профиль пока остаётся открытым решением.**
  - Рекомендация: асинхронный job-style профиль для единого API image/audio/video.
  - Влияние: ядро и доменные модели можно реализовывать до решения, HTTP-маршруты — после подтверждения.
- **[Critical override] Правило сохраняется как архитектурный принцип, но выключено до утверждения разрешённых признаков и условий.**
  - Причина: высокий confidence модели сам по себе не является достаточным основанием для безусловного повышения риска.

---

## 10. Краткое правило

```text
Текущее решение — в PROJECT.md или CONTRACTS.md.
Текущая работа — в ROADMAP.md.
Причина изменения — в CHANGELOG.md.
```

Если один и тот же полный текст оказался записан в двух документах, почти наверняка нарушена граница ответственности.
