# CONTRACTS.md

> Канонические контракты данных, внутренних интерфейсов и внешнего взаимодействия проекта.
>
> Версия документа: **1.0**  
> Дата фиксации: **2026-07-24**  
> Статус: **источник истины по интерфейсам и структурам данных**

---

## 0. Назначение документа

`CONTRACTS.md` фиксирует, **какими данными обмениваются компоненты системы**, какие значения считаются допустимыми и как меняются контракты.

Документ определяет:

- общие правила сериализации и именования;
- жизненный цикл задачи анализа;
- внутренние доменные модели;
- общий интерфейс анализатора и модели его результата;
- контракты требований и возможностей предобработки;
- контракт нормализованного признака;
- контракт риск-оценки и полноты анализа;
- итоговый JSON-результат;
- контракт конфигурации;
- логические операции WebUI и API;
- модель ошибок;
- интерфейс репозитория результатов;
- правила версионирования контрактов.

Документ **не описывает повторно**:

- конкретные forensic-алгоритмы, применимость метода и production-пороги — это область `METHODS.md`;
- происхождение и лицензии внешних источников — это область `REFERENCES.md`;
- процесс работы агента — это область `../AGENTS.md`;
- назначение, архитектуру, стек и неизменяемые инварианты — это область `PROJECT.md`;
- порядок разработки и текущий статус — это область `ROADMAP.md`;
- историю принятых изменений — это область `CHANGELOG.md`.

### 0.1. Статусы решений

Используются статусы:

- **FIXED** — контракт принят и обязателен;
- **CONDITIONAL** — контракт применяется при выполнении явно указанных условий;
- **OPEN** — решение не принято, реализация не должна его выдумывать;
- **EXAMPLE** — пример допустимой структуры или значения, не являющийся утверждённой настройкой.

### 0.2. Полномочия по областям

Общее ранжирование документов не применяется; карта областей — `PROJECT.md`
§0.2. `CONTRACTS.md` владеет интерфейсами, данными, схемами, валидацией,
сериализацией, ошибками и failure semantics, общими контрактами analyzer,
result/finding и preprocessing requirement/capability. Они не переносятся
в `METHODS.md`: тот задаёт конкретную методологию внутри этих контрактов.

Противоречие нормативных областей требует owner gate. Код и тесты служат
свидетельствами реализации; расхождение с документацией — drift, а не молчаливое
изменение контракта. Архивные файлы и история в `CHANGELOG.md` не переопределяют
текущие решения. Это уточнение владения не меняет продуктовые контракты.

---

## 1. Общие правила контрактов

### 1.1. Форматы

- Машиночитаемый обмен первой версии: **JSON UTF-8**.
- Конфигурация: **YAML UTF-8**, валидируемый Pydantic-моделями.
- Технические события: **JSON Lines**.
- Имена полей: `snake_case`.
- Имена перечислений: строчные значения `snake_case`.
- Денежные и локализованные числовые форматы не используются.
- Дробные числа сериализуются JSON-числами, а не строками.
- Все JSON-числа должны быть конечными: `NaN`, `Infinity` и `-Infinity`
  отклоняются как в прямых числовых полях, так и внутри вложенных JSON-структур;
  скрытая замена таких значений на `null` запрещена, включая стандартную JSON-
  сериализацию mutable-модели после прямого или вложенного изменения её
  первоначально провалидированного состояния.
- Размер файла указывается в байтах.
- Длительность указывается в секундах.
- Временные отметки указываются в UTC по ISO 8601 с суффиксом `Z`.

Пример времени:

```text
2026-07-24T14:35:22.314Z
```

### 1.2. Идентификаторы

`analysis_id`:

- является непрозрачной строкой;
- уникален в пределах хранилища результатов;
- создаётся системой, а не клиентом;
- не содержит оригинального имени файла, адреса пользователя или других персональных данных;
- может быть реализован на основе UUID/ULID, но клиент не должен зависеть от внутреннего формата.

Идентификаторы анализаторов и признаков:

- стабильны между запусками для одной логической сущности;
- не содержат пробелов;
- используют `snake_case` или стабильный префиксный формат.

### 1.3. Обязательные, необязательные и пустые поля

- Обязательное поле присутствует всегда, даже если значение равно `null`, только когда `null` имеет отдельный контрактный смысл.
- Необязательное неизвестное поле рекомендуется **не включать**, а не заполнять пустой строкой.
- Коллекции верхнего уровня итогового результата присутствуют всегда и используют пустой список `[]`, если элементов нет.
- Строка `"unknown"` не используется вместо отсутствующего значения без отдельного перечисления.
- `0` не используется как замена неизвестного значения.

### 1.4. Версионирование схем

Каждый итоговый результат содержит:

```json
"schema_version": "1.0"
```

Правила:

- изменение документации без изменения структуры данных не меняет `schema_version`;
- добавление необязательного обратно совместимого поля повышает минорную версию;
- удаление поля, переименование, изменение типа или смысла повышает мажорную версию;
- потребитель должен игнорировать неизвестные необязательные поля;
- производитель не должен менять смысл существующего поля без новой версии схемы.

**Статус: FIXED.**

### 1.5. Безопасность содержимого

В пользовательские ответы и результаты не включаются:

- токены и секреты;
- внутренние трассировки;
- произвольные полные пути файловой системы;
- содержимое исходного файла;
- бинарные данные;
- необработанный вывод внешних процессов;
- персональные сведения, не необходимые для сценария.

---

## 2. Перечисления доменной модели

### 2.1. Тип медиа `MediaType`

```text
image
audio
video
```

Иные значения в базовой версии не допускаются.

### 2.2. Канал поступления `SourceChannel`

```text
webui
api
```

Значения `mail_connector`, `siem`, `dlp`, `soar` не являются каналами ядра. Они указываются в поле `connector` или `external_system`, если файл пришёл через API.

### 2.3. Статус задачи `AnalysisStatus`

```text
queued
running
completed
partial
rejected
failed
```

Смысл:

| Значение | Смысл |
|---|---|
| `queued` | Задача зарегистрирована и ожидает обработки |
| `running` | Выполняется один из этапов обработки |
| `completed` | Анализ завершён, обязательная полнота достигнута |
| `partial` | Принятый файл проанализирован с неполным результатом анализаторов; риск может отсутствовать при `insufficient` |
| `rejected` | Файл отклонён до специализированного анализа |
| `failed` | Системная ошибка не позволила получить пригодный результат |

`low`, `medium`, `high` не являются статусами задачи.

### 2.4. Текущий этап `ProcessingStage`

```text
registered
validation
routing
queued
preprocessing
analysis
finding_formation
risk_assessment
result_formation
cleanup
persistence
finished
```

Поле этапа предназначено для диагностики и статуса долгой задачи. Оно не заменяет `AnalysisStatus`.

### 2.5. Статус анализатора `AnalyzerStatus`

```text
completed
skipped
not_applicable
error
timeout
```

| Значение | Смысл |
|---|---|
| `completed` | Анализатор выполнился и сформировал корректный результат |
| `skipped` | Включённый анализатор пропущен runtime policy |
| `not_applicable` | Входные данные не удовлетворяют условиям применимости |
| `error` | Анализатор завершился ошибкой |
| `timeout` | Превышено разрешённое время выполнения |

### 2.6. Серьёзность признака `FindingSeverity`

```text
weak
significant
critical
```

### 2.7. Уровень риска `RiskLevel`

```text
low
medium
high
```

Уровень риска отсутствует (`null`) для `rejected`, `failed` и результата с недостаточной полнотой, если политика не разрешает корректную оценку.

### 2.8. Статус полноты `CompletenessStatus`

```text
complete
partial
insufficient
not_assessed
```

### 2.9. Статус очистки `CleanupStatus`

```text
not_started
completed
partial
failed
```

---

## 3. Жизненный цикл задачи

### 3.1. Канонические переходы

```text
queued
  → running
      → completed
      → partial
      → rejected
      → failed
```

Уточнение:

- `rejected` на `routing` зарезервирован для factual normative routing decision
  после подтверждённого принятия задачи Stage 4; отсутствие внутреннего
  executor/route binding для уже подтверждённого Stage 3 канонического
  `MediaType` не является таким решением;
- `partial` возникает для принятой задачи с неполным результатом анализаторов; при
  `insufficient` пригодная риск-оценка может отсутствовать;
- `failed` возникает при системной ошибке, не позволяющей сформировать пригодную оценку;
- терминальный статус не возвращается в `queued` или `running` без создания новой задачи повторного анализа.

Stage 4 создаёт задачу в состоянии:

```text
status = queued
stage = registered
```

Каноническая последовательность этапов для принятой Stage 4 задачи начинается
так:

```text
registered → routing → queued → preprocessing
```

`queued_at` появляется только после фактически успешного enqueue, а не при
registry reservation или route lookup. Переход к `preprocessing` является
границей ответственности Stage 4. Последующие `analysis`, `finding_formation`,
`risk_assessment`, `result_formation`, `cleanup`, `persistence` и `finished`
остаются допустимыми значениями общей state machine, но Stage 4 не утверждает, что
этапы 5–8 были пройдены.

Терминальный жизненный цикл задачи проходит через
`cleanup → persistence → finished`. Ошибка очистки фиксируется отдельно и не
переписывает основной терминальный статус.
`finished` означает, что полный канонический `AnalysisResult` уже сохранён.
Терминальную задачу нельзя повторно поставить в очередь или перезапустить как ту
же задачу; повторный анализ требует нового жизненного цикла задачи по
каноническим контрактам.

До оценки риска выполнение анализа проходит следующий участок state machine;
владение терминальным завершением остаётся у `Stage4TaskProcessor`:

```text
QUEUED / QUEUED
→ RUNNING / PREPROCESSING
→ RUNNING / ANALYSIS
→ COMPLETED | FAILED / CLEANUP
→ тот же основной статус / PERSISTENCE
→ тот же основной статус / FINISHED
```

`TaskRegistry` остаётся единственной authority lifecycle mutations. Concrete
preprocessor и analyzer их не выполняют. `Stage4TaskProcessor` сохраняет
ownership execution claim, primary outcome, terminal settlement, cleanup и
публикацию `PERSISTENCE`/`FINISHED`. Канонический `AnalysisExecutionService`
реализует существующий порт
`TaskExecutor.execute(task) -> TaskExecutionOutcome`, не меняя его сигнатуру.

Оценка анализа использует следующий внутренний участок жизненного цикла:

```text
RUNNING / ANALYSIS + опубликованный Stage6TaskData
→ RUNNING / RISK_ASSESSMENT
→ COMPLETED | PARTIAL | FAILED / CLEANUP
→ тот же основной статус / PERSISTENCE
→ тот же основной статус / FINISHED
```

Переход в `RISK_ASSESSMENT` требует опубликованный `Stage6TaskData`.
`COMPLETED` и `PARTIAL` из `RISK_ASSESSMENT` требуют опубликованный
`Stage7TaskData`; настоящий внутренний сбой может завершиться `FAILED` без него.
`TaskExecutionOutcome` допускает `COMPLETED`, пригодный `PARTIAL` без искусственного
`ErrorDetail` и барьера безопасности очистки либо `FAILED` с обязательной безопасной
основной ошибкой. Рабочий исполнитель после формирования findings читает независимо
восстановленные авторитетные `AnalyzerResult[]` и `Finding[]`, передаёт их чистому
`AnalysisAssessmentService` вместе с активным планом анализаторов того же снимка
конфигурации и публикует `Stage7TaskData` до возврата основного результата
выполнения. `complete` соответствует `COMPLETED`, а `partial` и `insufficient` —
`PARTIAL`; `not_assessed` на этом пути является внутренним сбоем, а не пригодным
результатом.

Stage 8 Macro 1 уточняет единую последовательность терминальной фиксации принятой
задачи:

```text
основной исход
→ фактическая очистка
→ TerminalSettlement.FACT_READY
→ отделённый TerminalTaskFacts
→ кандидат на терминальную временную метку
→ prospective contexts + CleanupResult + отделённый TaskSnapshot
→ сборка, policy projection и отделённые repository/caller-копии AnalysisResult
→ PERSISTENCE
→ ResultRepository.save()
→ атомарные присвоение подготовленных CleanupResult + FINISHED,
  очистка settlement и удаление точного агрегата из TaskRegistry
→ возврат подготовленного TaskSnapshot
```

`TerminalTaskFacts` извлекается `TaskRegistry` только для авторитетной задачи в
`FACT_READY`. Это неизменяемая отделённая проекция канонических байтов и
фактических временных меток без ссылок на живые модели, путей файловой системы,
прав доступа к источнику или артефактам и иных дескрипторов владения.
`Stage4TaskProcessor` до перехода в persistence подготавливает prospective
contexts, `CleanupResult` и отделённый terminal snapshot, а сборку, policy
projection, обе отделённые копии `AnalysisResult` и единственный `save()`
делегирует узкому `ResultFinalizationService`; сам обработчик не дублирует
преобразование `AnalysisResult`. После успешной атомарной записи допускается
малое окно, в котором JSON уже существует, а реестр ещё показывает
`PERSISTENCE`. Обратное окно запрещено: `FINISHED` всегда означает сохранённый
канонический результат. Присвоение заранее подготовленных
`CleanupResult + FINISHED`, очистка settlement и identity-safe удаление того же
агрегата выполняются под одной блокировкой `TaskRegistry`; текущему caller
возвращается заранее подготовленный отделённый terminal snapshot. После её
освобождения завершённая история принадлежит `ResultRepository`; постоянный
terminal cache в памяти не создаётся.

Ошибка `save()` не повторяет анализ или очистку, не меняет фактический основной
статус и не публикует `FINISHED`. Задача остаётся в `PERSISTENCE`, расчёт — в
`FACT_READY`, владение финализацией освобождается, а в авторитетный реестр
добавляется безопасная ошибка `result_write_failed`. Stage 9 Macro 1 не вводит
автоматическую повторную попытку, durable recovery или восстановление после
перезапуска; такое поведение возможно только как отдельное последующее решение.

### 3.2. Внутренний контекст задачи `AnalysisContext`

Минимальные поля:

| Поле | Тип | Обязательность | Назначение |
|---|---|---:|---|
| `analysis_id` | string | да | Идентификатор анализа |
| `created_at` | datetime | да | Время регистрации |
| `status` | `AnalysisStatus` | да | Текущий статус |
| `stage` | `ProcessingStage` | да | Текущий этап |
| `source` | `SourceContext` | да | Источник поступления |
| `workspace_path` | internal path | внутреннее | Изолированная рабочая область |
| `media_type` | `MediaType|null` | да | Определённый тип или `null` до маршрутизации |
| `config_snapshot_id` | string | да | Идентификатор использованной конфигурации |
| `started_at` | datetime|null | да | Начало обработки |
| `finished_at` | datetime|null | да | Окончание обработки |

`workspace_path` не сериализуется во внешний результат.

`config_snapshot_id` равен полному SHA-256 единственной канонической JSON-
сериализации повторно провалидированного `AppConfig`. Неизменяемый снимок хранит
канонические байты и связывает контекст и задачу Stage 4, `PreprocessingDispatcher`,
`AnalyzerRegistry`/`AnalyzerOrchestrator`, `AnalysisExecutionService`, а также локальный для
задачи бюджет созданных артефактов и `ResultFinalizationService`. Значение
`processing.application_version` берётся из той же материализованной копии
единственного рабочего снимка. Разные экземпляры `AppConfig` с одинаковым содержимым
совместимы; идентичность объектов не используется. Компоненты работают с
отделёнными зафиксированными значениями, а несовпадение отклоняется немедленно
при сборке сервиса либо до предварительной обработки и ввода-вывода при выполнении
задачи.

`AnalysisContext` впервые создаётся Stage 4 только из фактического
`Stage3Accepted`: identity, registration time, `SourceContext` и
`ValidatedFileDescriptor.media_type` не угадываются и не заменяются значениями из
имени, MIME или external reference. Контекст не содержит ownership capability и
не используется как lease/handle. Для создаваемого Stage 4 контекста
`media_type` всегда non-null и равен factual
`Stage3Accepted.validated_file.media_type`; общая nullable capability поля не
разрешает Stage 4 терять уже подтверждённый тип.

### 3.3. Внутренняя задача и реестр Stage 4

Internal application model `AnalysisTask` может агрегировать:

- `AnalysisContext`;
- фактические `ValidationResult` и `ValidatedFileDescriptor` Stage 3;
- `Stage3Accepted` source data и непрозрачный `AcceptedSource`;
- registry созданных lifecycle-артефактов;
- factual `queued_at`;
- cleanup outcome;
- безопасные lifecycle errors и primary outcome.

На Stage 5 задача также может содержать управляемый реестром внутренний
`Stage5TaskData` с `PreparedMedia` и упорядоченным `tuple[_StoredAnalyzerResult, ...]`.
Каждая неизменяемая запись содержит `analyzer_id`, `media_type` и
`canonical_json: bytes`, без вложенных изменяемых `AnalyzerResult`. До захвата
блокировки реестра `append_stage5_analyzer_result()` повторно проверяет каноническую
модель и получает байты через единый `_serialize_analyzer_result` с пределом
из §8.5. Под блокировкой проверяются идентичность авторитетной задачи, тип медиа,
отсутствие повторного ID и состояние `RUNNING / ANALYSIS` после публикации
`PreparedMedia`; только затем запись добавляется в кортеж.

Внутренний `TaskRegistry._read_stage5_analyzer_results(task)` проверяет идентичность
задачи и фиксирует кортеж под блокировкой, затем вне блокировки создаёт свежие
канонические `AnalyzerResult` из сохранённых байтов. Изменения исходной модели или
результата чтения, включая вложенные словари и списки, не меняют сохранённые факты;
повторное чтение воспроизводит их в `CLEANUP` и `PERSISTENCE`, пока агрегат
остаётся live. После успешного `FINISHED` агрегат удаляется. Запись в этих
состояниях запрещена. Байты не публикуются через API чтения или `TaskSnapshot`.
Эти данные хранятся только внутри процесса для последующих Stages 6–8: отдельный
репозиторий, persistence, промежуточный `AnalysisResult` и
`ResultRepository.save()` не создаются.

Stage 6 хранит нормализованные `Finding[]` в отдельном sibling task state и не
расширяет смысл `Stage5TaskData`. Новое состояние остаётся internal-only,
сохраняет связь каждого finding с `source_analyzer_id` и
`source_analyzer_version` и не вводит промежуточный `AnalysisResult`, persistence
или public schema.

Stage 7 хранит `AnalysisCompleteness`, `RiskAssessment` и `Recommendation` в
отдельном `Stage7TaskData`. Каждое значение сохраняется как канонические
JSON-байты UTF-8, повторно провалидированные перед единственной атомарной
публикацией в `RUNNING / RISK_ASSESSMENT`. Публикация требует тот же объект
авторитетной задачи, существующие `Stage5TaskData` и `Stage6TaskData` и
отсутствующее прежнее состояние Stage 7. Внутреннее чтение через
`TaskRegistry._read_stage7_assessment(task)` повторно выполняет
`model_validate_json` и возвращает новые независимо восстановленные
провалидированные значения Pydantic, в том числе в `PERSISTENCE` до успешного
terminal settlement. После `FINISHED` полная завершённая проекция доступна из
сохранённого `AnalysisResult`, а не из `TaskRegistry`.
`Stage7TaskData` не входит в `TaskSnapshot`, публичную схему, постоянное хранение
или `AnalysisResult`.

До visible terminal publication aggregate может содержать минимальный
internal-only `TerminalSettlement`. Он не входит в `TaskSnapshot`, external JSON,
domain schema или persistence model. Его фазы:

```text
CLAIMED → CLEANUP_IN_PROGRESS → FACT_READY
```

Claim создаётся только для task в `cleanup` и до первого physical cleanup side
effect; duplicate owner запрещён. Factual progress cleanup attempts, artifacts,
source и quarantine сохраняется в settlement. `FACT_READY` означает завершённый
immediate physical cleanup workflow, который для этой task больше не повторяется.
После `FACT_READY` формируются отделённые факты терминального состояния и
терминальная временная метка, prospective contexts, `CleanupResult` и отделённый
`TaskSnapshot`; затем собираются и policy-проецируются `AnalysisResult` и его
отделённые repository/caller-копии. Лишь после завершения этой fallible-подготовки
выполняются переход в `PERSISTENCE` и единственный `save()`, а заранее
подготовленные `CleanupResult + FINISHED` присваиваются авторитетной задаче только
после успешной записи.

Для результата со статусом `FAILED` и неподтверждённым корректным завершением
процесса фаза `CLAIMED` может содержать внутренний барьер безопасности очистки
без добавления нового состояния жизненного цикла. Владелец терминального
завершения вызывает его ограниченную по времени проверку вне глобальной
блокировки `TaskRegistry`. Пока подтверждение не получено, владение освобождается,
а задача остаётся в `FAILED / CLEANUP`; `CLEANUP_IN_PROGRESS`, физическая очистка
и `FINISHED` запрещены. Существующие точки восстановления повторяют проверку.
`Exception` из `try_confirm_safe()` также означает неподтверждённую безопасность:
барьер сохраняется, а очистка не начинается. После успешного подтверждения
барьер удаляется и продолжается обычный путь `TerminalSettlement`. Барьер и
сохранённая ссылка на дочерний процесс, включая рабочий процесс анализатора, не
входят в `TaskSnapshot`, внешнюю схему, сериализацию или безопасные ошибки.

После успешного запуска worker/subprocess прерывания `KeyboardInterrupt`,
`SystemExit` и другие наследники `BaseException` в ожидании, IPC или обработке
вывода проходят ограниченную последовательность остановки и подтверждения reap.
При подтверждённой безопасности исходное прерывание поднимается повторно.
При неподтверждённом reap внутренний сигнал переносит исходное прерывание вместе
с тем же барьером до `Stage4TaskProcessor`: он сначала сохраняет барьер в
`TerminalSettlement` и выполняет обычную проверку безопасности, затем повторно
поднимает исходное прерывание. Оно не становится обычным результатом анализатора
`ERROR`; при небезопасном процессе физическая очистка, освобождение исходного
файла и `FINISHED` остаются запрещены до успешного восстановления.

Это внутренний aggregate, который не меняет внешнюю schema `1.0`.

Локальный типизированный in-process `TaskRegistry` является authoritative source
текущего живого состояния Stage 4 и незавершённой recovery-работы. Успешно
сохранённый агрегат удаляется после атомарной публикации `FINISHED`; завершённая
история читается из `ResultRepository`. Реестр не является JSON-persistence,
базой данных, terminal cache или restart/durable recovery store. Stage 4 не
вводит восстановление незавершённых задач после перезапуска процесса.

Stage 3 registration и Stage 4 lifecycle используют один shared
`AuthoritativeLifecycleClock`. Structural raw `Clock` является только source of
samples. Valid authoritative sample обязан быть `datetime`, timezone-aware,
иметь canonical zero UTC offset, не регрессировать и удовлетворять explicit lower
bound операции. Invalid sample не преобразуется через `astimezone()` и не
становится authoritative timestamp.

После первого valid sample authoritative calendar anchor продолжается по
monotonic elapsed time при ordinary raw exception, naive/non-zero-offset,
regressing или chronology-invalid sample. Process wall clock не используется как
fallback epoch. До первого valid anchor timestamp не фабрикуется: Stage 3
registration/handoff не подтверждается, а time-dependent janitor sweep
пропускается. Lower bound является validation contract и не реализуется через
`max(sample, not_before)` или иную скрытую chronology repair.

### 3.4. Receiver commit и каноническая маршрутизация

Stage 4 receiver выполняет provisional phase в следующем порядке:

```text
verify Stage3Accepted identity
→ build truthful AnalysisContext / AnalysisTask
→ reserve TaskRegistry entry
→ resolve canonical route
→ enqueue successfully
→ return normally
```

Нормальный return является логическим handoff commit: только тогда ownership и
cleanup obligation переходят Stage 4. До него cleanup owner остаётся Stage 3.
Если любая операция, включая enqueue, завершается исключением, Stage 4 удаляет
provisional registry/queue state и поднимает безопасное внутреннее исключение;
handoff не подтверждается, Stage 3 формирует `failed` и выполняет pre-handoff
cleanup. После нормального receiver confirmation ownership не возвращается Stage
3.

Route lookup выполняется до handoff commit по фактическому
`ValidatedFileDescriptor.media_type`. Канонические MVP bindings обязательны для:

```text
MediaType.IMAGE
MediaType.AUDIO
MediaType.VIDEO
```

Отсутствие binding для одного из этих значений — внутренняя/infrastructure
receiver initialization failure, а не `unsupported_media_type`, normative input
rejection или Stage 4 `rejected`. Receiver поднимает безопасное внутреннее
исключение, оставляя handoff неподтверждённым. Возможность transition
`routing → rejected` сохраняется для будущей factual downstream policy после
подтверждённого ownership; Stage 4 MVP может не иметь production path, который
использует этот transition.

### 3.5. Cleanup recovery и deterministic sweep

Для cleanup, которым уже владеет Stage 4, первая attempt выполняется всегда. Значение
`cleanup_retries=N` означает `1` initial attempt и до `N` дополнительных
немедленных последовательных retries; после первого полного success retries не
выполняются.

Quarantine применяется только при `quarantine_enabled=true` и только после
исчерпания всех immediate attempts без полного success. Канонический путь:

```text
<temporary_storage.root_path parent>/quarantine/<analysis_id>
```

Для default layout это `runtime/quarantine/<analysis_id>`. Путь является
application-owned, строится только из validated system `analysis_id` и никогда не
использует filename, MIME, `SourceContext` или external reference. Quarantine —
не долговременный persistent repository; durable metadata repository для него не
создаётся.

`ttl_minutes` применяется к stale Stage 4 workspace. Возраст определяется по
последнему application-owned filesystem modification time, но filesystem age
никогда не является достаточным условием cleanup. Обязательный invariant:

```text
workspace eligible for TTL cleanup
ONLY IF
analysis_id не защищён pre-handoff ownership temporary input owner
AND
analysis_id is NOT present as an active/non-terminal task in TaskRegistry
```

Janitor запрещено cleanup или quarantine workspace живой задачи независимо от
его filesystem mtime. Проверка pre-handoff protection и выдача разрешения на
cleanup выполняются тем же temporary input owner: под короткой thread-safe
state guard он атомарно проверяет pre-handoff protection и публикует janitor
claim для конкретного `analysis_id`. Пока claim опубликован, создать новую
pre-handoff protection того же `analysis_id` нельзя; затем
`TaskRegistry.cleanup_if_inactive()` и физический cleanup выполняются без
глобальной owner guard, а claim снимается в `finally`. Поэтому раздельное окно
`check-active() → delete()` для одного `analysis_id` запрещено, но медленная
операция одного analysis не блокирует unrelated analyses. Минимальный
deterministic MVP sweep запускается при старте Stage 4 scheduler, после cleanup
terminal task и при graceful shutdown; отдельный daemon или background timer не
вводится.

Для каждого непосредственного безопасного дочернего workspace sweep:

1. проверяет, что кандидат является direct child и имеет safe analysis-id shape;
2. исключает active/non-terminal entries authoritative `TaskRegistry`;
3. определяет TTL eligibility;
4. выполняет configured cleanup attempts;
5. применяет quarantine только после retry exhaustion, если он включён.

Symlink и suspicious/unknown entries не follow и не интерпретируются как trusted
workspace. Они обрабатываются консервативно, и система не заявляет cleanup
success без фактического безопасного удаления. Stage 9 Macro 2 требует перед
destructive recovery повторно подтвердить root, direct-child identity и всё
удаляемое дерево как набор ordinary directories/regular files без symlink,
junction или иного detectable reparse point. Подозрительный объект остаётся на
месте и создаёт safe recovery issue; `shutil.rmtree()` и quarantine rename для
него запрещены.

После `quarantine_ttl_hours` eligible quarantined item получает cleanup attempt
во время sweep. При success item удаляется. При failure item остаётся в
quarantine, безопасный технический failure фиксируется/журналируется и success не
заявляется; следующий eligible sweep может повторить попытку.

После определения primary `completed`/`failed` он остаётся immutable независимо
от cleanup outcome. Общий `Stage4TaskProcessor` является единственным owner
physical cleanup и terminal settlement recovery для runner, worker, pending,
invalid-started-at и `BaseException` paths. После `FACT_READY` recovery выполняет
только authoritative terminal timestamp и atomic registry publication; filesystem
cleanup, attempts и quarantine decision не повторяются. `WorkspaceJanitor` не
terminalizes active task и не восстанавливает primary outcome.

---

## 4. Источник поступления `SourceContext`

### 4.1. Модель

```json
{
  "channel": "api",
  "connector": "mail_connector",
  "external_system": "corporate_mail_gateway",
  "external_reference": "mail-784512"
}
```

### 4.2. Поля

| Поле | Тип | Обязательность | Ограничение |
|---|---|---:|---|
| `channel` | `SourceChannel` | да | `webui` или `api` |
| `connector` | string|null | нет | Идентификатор внешнего коннектора |
| `external_system` | string|null | нет | Логическое имя внешней системы |
| `external_reference` | string|null | нет | Внешний идентификатор сообщения/объекта |

Адрес отправителя электронной почты не является обязательным полем базового контракта. Если он нужен интеграции, его передача требует отдельной политики персональных данных.

---

## 5. Сведения о файле

### 5.1. Входной дескриптор `InputFileDescriptor`

| Поле | Тип | Обязательность |
|---|---|---:|
| `original_name` | string | да |
| `declared_content_type` | string|null | да |
| `size_bytes` | integer | да |
| `received_at` | datetime | да |

Правила:

- `original_name` используется только для отображения и доменного результата;
- `original_name` не включается в технический журнал без отдельного безопасного
  sanitization contract;
- имя не используется для формирования системного пути;
- для MVP `original_name` обязан содержать расширение;
- `file.mp4` и `archive.tar.mp4` дают нормализованное расширение `mp4`;
- `file`, `file.` и `.mp4` считаются именами без расширения и отклоняются с
  кодом `missing_extension`;
- ведущая точка не входит в значение расширения, обычное расширение приводится
  к lowercase;
- расширение извлекается безопасно, но не используется в системном пути или
  внутреннем имени временного input;
- `declared_content_type=null` является допустимым входом и само по себе не
  приводит к отклонению;
- `size_bytes` равен фактически измеренному при потоковом intake размеру, а не
  недоверенному `Content-Length`;
- содержимое файла передаётся отдельно от дескриптора.

Внешний адаптер передаёт поток и доступные исходные сведения, но не определяет
`size_bytes`. Intake service формирует `InputFileDescriptor` после фактического
измерения controlled input.

### 5.2. Проверенный дескриптор `ValidatedFileDescriptor`

```json
{
  "original_name": "video_message.mp4",
  "extension": "mp4",
  "declared_mime_type": "video/mp4",
  "detected_mime_type": "video/mp4",
  "media_type": "video",
  "size_bytes": 48231520,
  "sha256": "...",
  "signature_match": true,
  "safe_read": true,
  "technical_parameters": {}
}
```

Обязательные смысловые поля:

- оригинальное имя;
- нормализованное расширение;
- заявленный MIME, если был передан;
- обнаруженный MIME;
- тип медиа;
- размер;
- SHA-256;
- результат проверки сигнатуры;
- результат безопасного чтения;
- технические параметры.

### 5.3. Технические параметры

Параметры зависят от типа медиа и хранятся как типизированная вложенная модель.

Изображение:

- ширина;
- высота;
- формат;
- цветовой режим;
- число кадров, если применимо;
- наличие метаданных.

Аудио:

- длительность;
- частота дискретизации;
- число каналов;
- формат/кодек;
- битрейт, если доступен.

Видео:

- длительность;
- контейнер;
- видеокодек;
- аудиокодек, если есть;
- ширина и высота;
- частота кадров;
- битрейт, если доступен;
- наличие аудиодорожки.

Неизвестные параметры не заполняются вымышленными значениями.

Естественно необязательные metadata и технические параметры могут отсутствовать
только там, где соответствующее поле допускает `null`. Отсутствие EXIF или иных
необязательных metadata само по себе не является validation failure, finding или
основанием для изменения риска. Если обязательный параметр невозможно получить
при безопасном probe/decode, `ValidatedFileDescriptor` сформировать нельзя.

---

## 6. Контракт первичной проверки

### 6.1. `ValidationResult`

```json
{
  "accepted": true,
  "checks": [
    {
      "code": "file_size_allowed",
      "passed": true,
      "message": "Размер файла соответствует ограничению."
    }
  ],
  "errors": [],
  "validated_file": {}
}
```

Поля:

| Поле | Тип | Обязательность |
|---|---|---:|
| `accepted` | boolean | да |
| `checks` | array of `ValidationCheck` | да |
| `errors` | array of `ErrorDetail` | да |
| `validated_file` | `ValidatedFileDescriptor|null` | да |

### 6.2. Обязательные проверки

- непустой файл;
- наличие расширения;
- допустимое расширение;
- допустимый обнаруженный MIME;
- фактическая сигнатура;
- соответствие заявленного и фактического типа, только если заявленный MIME
  присутствует;
- безопасное чтение/декодирование;
- обязательные технические параметры;
- поддерживаемый тип медиа;
- максимальный размер для определённого типа медиа;
- SHA-256 для принятого файла.

Специализированный анализ не запускается при `accepted=false`.

`declared_content_type=null` и `declared_mime_type=null` не являются причиной
отклонения. В этом случае consistency check между заявленным и обнаруженным MIME
логически неприменим, а остальные проверки выполняются. Allowed MIME проверяется
по обнаруженному фактическому типу, а не по недоверенному declared MIME.

### 6.3. MVP allowlist и нормативная матрица форматов

MVP принимает только следующие согласованные сочетания. Дополнительные
расширения или MIME-алиасы не входят в allowlist без отдельного изменения
контракта.

| MediaType | Extension | Detected MIME | Фактическая сигнатура/контейнер | Safe reader/decode |
|---|---|---|---|---|
| image | `jpg`, `jpeg` | `image/jpeg` | JPEG markers | полный image decode |
| image | `png` | `image/png` | PNG signature | полный image decode |
| image | `webp` | `image/webp` | RIFF/WEBP | полный image decode |
| audio | `wav` | `audio/wav` | RIFF/WAVE | controlled audio probe и bounded decode |
| audio | `mp3` | `audio/mpeg` | ID3 или MPEG audio frames | controlled audio probe и bounded decode |
| audio | `flac` | `audio/flac` | FLAC marker | controlled audio probe и bounded decode |
| audio | `m4a` | `audio/mp4` | совместимый ISO BMFF/M4A container | controlled audio probe и bounded decode |
| video | `mp4` | `video/mp4` | совместимый ISO BMFF/MP4 container | controlled video probe и bounded decode |
| video | `mov` | `video/quicktime` | совместимый QuickTime container | controlled video probe и bounded decode |
| video | `avi` | `video/x-msvideo` | RIFF/AVI | controlled video probe и bounded decode |
| video | `mkv` | `video/x-matroska` | Matroska/EBML | controlled video probe и bounded decode |

Принимаются только сочетания extension, detected MIME, сигнатуры/контейнера и
`MediaType`, согласованные одной строкой матрицы. Declared MIME не заменяет
detected MIME и, если передан, отдельно проверяется на согласованность.

### 6.4. Ограничение размера и SHA-256

До определения фактического `MediaType` hard limit равен максимальному из
настроенных `max_file_size_mb.image`, `audio` и `video`. После определения типа
к фактически измеренному размеру применяется соответствующий per-media limit.
Превышение любого применимого лимита является controlled rejection с
`file_too_large`.

Extension, declared MIME, `original_name` и `Content-Length` не выбирают
первоначальный лимит и не задают фактический `size_bytes`. Вход читается порциями;
фактический размер и SHA-256 рассчитываются в том же intake pass. Конкретные
числовые лимиты остаются конфигурацией.

До регистрации Stage 3 HTTP mutation boundary независимо ограничивает полный
request body:

```text
GLOBAL_BODY_LIMIT =
max(max_file_size_mb.image, max_file_size_mb.audio, max_file_size_mb.video)
* 1_048_576
+ 1_048_576 bytes multipart envelope
```

Считаются фактически полученные body bytes; `Content-Length` допускается только
как ранняя оптимизация отказа. Ровно `GLOBAL_BODY_LIMIT` байт разрешено передать
parser, превышение возвращает transport `413 file_too_large` без `analysis_id`,
result links, Stage 3 registration или workspace. Это не заменяет per-media
проверку Stage 3: request ниже global cap может после определения `MediaType`
получить канонический зарегистрированный `413` по более узкому лимиту с
сохранённым терминальным результатом.

Application boundary ограничивает только байты, уже переданные ASGI-приложению,
и защищает multipart parser/spool. Она не заменяет отдельные deployment limits
Uvicorn, reverse proxy или другого upstream transport, если такой слой
используется.

### 6.5. Семантика безопасного чтения

Для image `safe_read=true` означает полное безопасное декодирование и получение
всех обязательных технических параметров.

Для audio и video полный decode всего файла на первичной проверке не требуется.
`safe_read=true` означает controlled safe open/probe, получение обязательных
технических параметров и ограниченное декодирование, достаточное для
подтверждения читаемости. Внешние процессы имеют timeout. Для video это не
означает, что каждый кадр файла уже декодирован.

Конкретные пределы bounded decode являются конфигурацией или implementation
detail. Первичная проверка не создаёт нормализованные копии, key frames,
аудиофрагменты, спектрограммы, извлечённые аудиодорожки или иные preprocessing-
артефакты.

### 6.6. Внутренний контракт временного владения

Логическая цепочка безопасного intake:

```text
external adapter
→ intake application service
→ temporary input owner
→ file validator
→ accepted ownership handoff
  или rejected / failed + cleanup
```

Temporary input owner создаёт `runtime/temp/<analysis_id>`, формирует внутреннее
имя input без пользовательских строк, потоково записывает controlled source,
предоставляет validator непрозрачную внутреннюю ссылку и удаляет принадлежащий
ему ресурс по команде intake service. Validator не владеет workspace и не
выполняет cleanup.

Каталог создаётся с минимально необходимой для текущего локального runtime
политикой доступа и изолируется от workspace других `analysis_id`. Temporary root
и каждый workspace должны быть ordinary directories без symlink, junction или
иного detectable reparse point; workspace обязан оставаться точным direct child
root. Эти инварианты повторно проверяются перед ingest, controlled read/local-path
callback, cleanup и quarantine. Canonical `source`, если он существует, обязан
быть ordinary regular file без detectable reparse; suspicious source не
читается, не удаляется и не помещается в quarantine. Создание source использует
exclusive create и доступный на платформе `O_NOFOLLOW`; controlled read сверяет
identity открытого descriptor с проверенным path object.

Новые sensitive directories запрашивают `mode=0o700`; source и временный result
создаются с stdlib exclusive/private file semantics, а JSONL handler полагается
на private log directory и стандартную политику создания `logging`. На Windows
это не является проверкой или гарантией ACL: существующие ACL не переписываются,
а deployment parent обязан принадлежать и быть writable только доверенным
account. Stdlib-недоступная проверка ACL является эксплуатационной prerequisite,
а не подтверждённым runtime invariant.

Успешный внутренний handoff логически содержит:

```text
ValidatedFileDescriptor
+ opaque owned-source / lease / controlled handle
```

Точная Python-форма handle является implementation detail. Handle и внутренний
путь не входят в `ValidatedFileDescriptor`, `ValidationResult` или внешний JSON.
Полный `AnalysisContext` для Stage 3 не требуется. До handoff достаточно
`analysis_id`, `SourceContext`, времени регистрации/приёма и temporary ownership
handle.

До успешного handoff owner отвечает за cleanup при rejection и exception. После
handoff Stage 4 принимает ownership и отвечает за дальнейший lifecycle и
последующую очистку accepted input. Если handoff не состоялся, ownership остаётся
у Stage 3. Pre-handoff protection регистрируется у temporary input owner до
появления workspace в файловой системе и сохраняется через move-style transfer.
Во время `receiver.accept()` protection остаётся опубликованной без удержания
глобальной owner guard и снимается коротким атомарным transition только после
успешного receiver commit. При исключении receiver protection остаётся активной,
пока Stage 3 выполняет свою единственную ordinary physical cleanup attempt.
После завершения этой attempt Stage 3 workflow ownership заканчивается и
protection снимается как при успехе, так и при обычном `OSError`; не удалённый
residue становится eligible для существующего TTL/recovery после проверки
`TaskRegistry`. Новый retry Stage 3 не выполняется.

Операция subprocess/media, которая может оставить reader/process незавершённым,
передаёт до Stage 3 внутренний cleanup safety barrier. Это private protocol, а не
поле domain/API. Если `try_confirm_safe()` не вернул ровно `true` или сам завершился
ошибкой, Stage 3 запрещены unlink source, удаление workspace и quarantine;
`CleanupResult` фиксирует `failed`, а исходный ресурс остаётся под pre-handoff
protection. После подтверждения barrier действует обычная cleanup policy. Ошибки
validation, не имеющие активного reader/process, barrier не создают и очищаются
как прежде. То же правило действует для `BaseException`/`finally`: safety barrier
нельзя обойти best-effort cleanup.

### 6.7. Прикладной результат Stage 3

Единый integrated intake service возвращает внутренний прикладной результат:

```text
Stage3Outcome = Stage3Accepted | Stage3Terminal
```

Это application-level boundary между Stage 3 и downstream lifecycle, а не
внешний API/JSON contract и не публичная доменная модель Этапа 2. Он не изменяет
`schema_version` итогового JSON.

Сам Stage 3 не формирует `AnalysisResult`. В частности, ему запрещено заполнять
вымышленные временные метки очереди, `config_snapshot_id`, значения обработки,
оценку риска, рекомендацию или файловый дескриптор с неизвестным фактическим
размером. Для зарегистрированного `Stage3Terminal` общий финализатор Stage 8
предоставляет синхронную операцию, которую вызовет внешняя граница Macro 2. Она
формирует и сохраняет терминальный `AnalysisResult` только из фактических данных
и единого рабочего снимка конфигурации.

#### `Stage3Accepted`

Успешный результат по смыслу содержит:

- фактический `analysis_id`;
- время успешной регистрации;
- `SourceContext`;
- успешный `ValidationResult`;
- тот же `ValidatedFileDescriptor`, который присутствует в validation result;
- непрозрачную controlled source capability, переданную downstream lifecycle.

Обязательные инварианты:

```text
validation.accepted == true
validation.validated_file != null
```

`Stage3Accepted` не является `AnalysisResult`, не получает искусственные
`AnalysisStatus` или `ProcessingStage` и не содержит findings, risk,
recommendation, `CleanupResult` или filesystem path. После подтверждённого
receiver commit из раздела 3.4 обязанность cleanup больше не принадлежит Stage 3.

#### `Stage3Terminal`

`Stage3Terminal` используется только после успешной регистрации анализа, поэтому
`analysis_id`, registration timestamp и `SourceContext` обязательны. Результат
содержит только фактически доступные Stage 3 данные:

- `InputFileDescriptor | null`;
- `ValidationResult | null`;
- `ValidatedFileDescriptor | null`;
- terminal `AnalysisStatus`: только `rejected` или `failed`;
- terminal `ProcessingStage`: `finished`;
- `analyzers=[]`;
- `findings=[]`;
- completeness=`not_assessed`;
- оценка риска=`null`;
- recommendation=`null`;
- `CleanupResult | null` согласно разделу 6.9;
- массив безопасных `ErrorDetail` с primary reason.

Отсутствующие значения не заменяются placeholders. `ValidationResult` равен
`null`, если primary validation не запускалась или не завершилась нормативным
результатом. `ValidatedFileDescriptor` присутствует только если validation была
успешно завершена до последующего системного сбоя, например failed handoff.

### 6.8. Сбой до регистрации

Если системный `analysis_id` не удалось получить либо успешная Stage 3
регистрация не была установлена, сервис не создаёт `Stage3Terminal` и не
фабрикует идентификатор. Такой сбой покидает application boundary как безопасное
типизированное pre-registration exception.

Pre-registration exception не является validation rejection или
`AnalysisResult` и не раскрывает исходное сообщение внутреннего исключения,
filesystem path, traceback или другие implementation details. После успешной
регистрации обычные системные сбои Stage 3 преобразуются integrated service в
фактический `Stage3Terminal` со статусом `failed`.

### 6.9. Cleanup terminal outcome

Если `OwnedSource` никогда не был создан, cleanup не требовался и
`Stage3Terminal.cleanup=null`. `CleanupStatus.NOT_STARTED` не используется как
неявный синоним «cleanup not required».

Если Stage 3 получил ownership и завершает `rejected` или `failed` до успешного
handoff, выполняется ровно одна immediate cleanup attempt. Её фактический
результат записывается в обязательный для этого случая `CleanupResult`.
Cleanup retry, TTL и quarantine остаются ответственностью Stage 4 и не
применяются Stage 3. Исключение составляет safety refusal из раздела 6.6: он не
является физической attempt и запрещает опасный cleanup, но всё равно даёт
фактический `CleanupResult(status=failed)` без ложного заявления об удалении.
При safety refusal pre-handoff protection не снимается. Ordinary physical
attempt считается завершённой после success или преобразованного в
`TemporaryInputCleanupError` `OSError`; при `BaseException`/interruption
безопасность состояния автоматически не подтверждается, поэтому protection
остаётся активной.

Cleanup failure не меняет и не маскирует primary outcome:

- validation rejection остаётся `rejected`, validation errors сохраняются, а
  cleanup failure отражается отдельно в `CleanupResult`;
- system failure остаётся `failed`, primary safe system error сохраняется, а
  cleanup error отражается отдельно;
- handoff failure является `failed`; primary handoff/system cause и cleanup
  failure сохраняются раздельно.

Результат не должен заявлять успешное удаление, если фактическая cleanup attempt
завершилась частично или неуспешно.

### 6.10. Pre-detection hard limit

`FileTooLargeError`, возникший во время bounded intake до primary validation,
является нормативным input rejection:

```text
status = rejected
error.code = file_too_large
validation_result = null
```

Synthetic `ValidationResult` не создаётся. `observed_size_bytes` означает только
число байтов, достаточное для подтверждения превышения hard limit, и не выдаётся
за полный фактический размер внешнего файла.

### 6.11. Accepted ownership handoff

До нормального возврата узкого downstream receiver после полного commit из
раздела 3.4 обязанность cleanup остаётся у Stage 3. Только после такого
подтверждения она переходит downstream lifecycle. Минимальное внутреннее
направление ownership state:

```text
owned
→ handed_off
→ released
```

Это implementation-private state, а не domain enum или сериализуемый контракт.
Успешный pre-handoff cleanup переводит `owned` непосредственно в `released`, не
создавая ложного handoff. Неуспешная ordinary physical attempt сохраняет
фактические признаки неудалённого ресурса, но завершает Stage 3 workflow
ownership и снимает pre-handoff protection, чтобы residue обслуживался
существующим janitor recovery; новый private/domain state для этого не вводится.
Handoff имеет move-style semantics: исходная Stage 3 capability после transfer
недействительна; double transfer, transfer released source и transfer foreign
ownership запрещены. Успешный handoff запрещает последующий cleanup со стороны
Stage 3. Если receiver не подтвердил handoff, ownership и cleanup obligation
остаются у Stage 3 и выполняется одна immediate cleanup attempt. Receiver обязан
откатить provisional Stage 4 state перед исключением; Stage 3 сохраняет safe
primary receiver failure отдельно от cleanup outcome. Pre-handoff protection
заменяется авторитетным Stage 4 ownership только внутри coordinated receiver
commit; состояния без защиты одного из этих владельцев между ними нет.

Узкий receiver port не является универсальным lease/capability framework и не
реализует Stage 4. Stage 3 заканчивается либо accepted validated descriptor и
подтверждённым controlled ownership handoff, либо terminal `rejected`/`failed` с
фактическим pre-handoff cleanup outcome. Concrete downstream lifecycle,
`AnalysisContext`, state machine, queue, routing, concurrency, executor/process
lifecycle, artifact registry, eventual accepted-source cleanup, retries, TTL и
quarantine принадлежат Stage 4.

### 6.12. Adapter-neutral boundary

Integrated Stage 3 service принимает по смыслу:

```text
binary stream
original_name
declared_content_type | null
SourceContext
```

Application contract не зависит от FastAPI `UploadFile`. HTTP/WebUI analysis
wiring реализуется на соответствующей последующей стадии.

---

## 7. Контракт предварительной обработки

### 7.1. Общая модель `PreparedMedia`

`PreparedMedia` и `PreparedArtifact` — immutable/frozen internal application
models с непрозрачными internal references. Они не являются external/public
domain schema, не сериализуются в `AnalysisResult` или `AnalyzerResult`, не
публикуют physical filesystem paths и не встраивают binary media data в JSON.
Canonical public `AnalyzerResult` сохраняется и не заменяется альтернативной
моделью.

Общие поля:

| Поле | Тип | Назначение |
|---|---|---|
| `analysis_id` | string | Связь с задачей |
| `media_type` | `MediaType` | Маршрут обработки |
| `source_file_ref` | opaque internal ref | Контролируемая ссылка на принятый source |
| `artifacts` | array of `PreparedArtifact` | Созданные промежуточные данные |
| `metadata` | object | Извлечённые метаданные |
| `warnings` | array | Предупреждения подготовки |

### 7.2. `PreparedArtifact`

Минимальные поля:

- `artifact_id`;
- `artifact_type`;
- внутренняя ссылка;
- формат;
- временной интервал или номер кадра, если применимо;
- признак необходимости удаления.

Допустимые типы включают:

```text
normalized_image
sampled_frame
audio_fragment
spectrogram
extracted_audio_track
metadata_snapshot
```

Artifact IDs и physical locations создаются приложением и не выводятся из
`original_name`, MIME, `SourceContext` или `external_reference`. Для каждого
filesystem artifact cleanup obligation сначала резервируется/регистрируется в
существующем `WorkspaceArtifactRegistry`, и только затем выполняется physical
creation/write. Partial или ещё не созданный после сбоя artifact остаётся
известной cleanup obligation. Отдельная подсистема очистки предобработки не создаётся.

До резервирования каждый компонент пути, созданного приложением, проверяется
по правилам Windows независимо от ОС: завершающие пробелы и точки запрещены,
сохраняются ограничение имён символами ASCII и запреты на выход за пределы
рабочего каталога, указание диска, ADS и зарезервированные имена.
Реестр хранит канонический ключ цели из компонентов в нижнем
регистре и запрещает повторное резервирование той же цели другим ref.
Точное сравнение компонентов сохраняет допустимые соседние и вложенные пути,
включая имена с общим текстовым префиксом; идентичность реестра/ref не меняется.

Перед каждым trusted artifact path callback registry повторно подтверждает
workspace и все уже существующие intermediate parents как ordinary directories
без detectable reparse, а существующий target — как ordinary regular file.
Cleanup применяет ту же проверку и не unlink/rmdir suspicious target или parent.
Enforcement находится на общей artifact capability boundary и не дублируется в
каждом analyzer/preprocessor.

Для созданных предобработкой артефактов одной задачи установлен единый внутренний предел
количества `_MAX_GENERATED_ARTIFACTS = 256`. Производитель аудио вычисляет
`N = ceil(duration / fragment_duration)` без создания коллекции интервалов и до
первой регистрации проверяет `1 + N + S <= 256`, где `S` обозначает фактически
требуемую спектрограмму. Тот же предел защищают `PreparedMedia` и `WorkerRequest`.

Для типа медиа `m` совокупный максимальный физический размер всех созданных артефактов
не превышает `B_m = limits.max_file_size_mb[m] * 1_048_576` байт; отдельно ограниченный
исходный файл в `B_m` не входит. Локальный для задачи внутренний бюджет создаётся только
из авторитетного снимка конфигурации. Для PCM-аудио выполняется консервативная
предварительная оценка по длительности, частоте дискретизации, числу каналов, 16-битным
знаковым отсчётам, накладным расходам контейнера и необязательной спектрограмме;
обязательный механизм потоковой записи ограничивает фактический размер для всех типов медиа.
Превышение создаёт безопасную неповторяемую ошибку `stage5_resource_limit`, а уже
зарегистрированный частичный артефакт остаётся обязанностью очистки.

### 7.3. Controlled source access

Предобработка переиспользует opaque `AcceptedSource`. Stream consumers получают
controlled read access. Trusted preprocessing/FFmpeg infrastructure может
использовать узкую callback boundary по смыслу
`AcceptedSource.with_local_source_path(trusted_operation)`, но physical path не
становится public property, не передаётся arbitrary analyzer code, не входит в
`AnalyzerRequest`, safe result/error или serialization и не меняет Stage 3/4
ownership semantics.

### 7.4. Нормативные preprocessing representations

- Image: lossless PNG без resize, RGB/RGBA normalization и применённая EXIF
  orientation; исходный `ValidatedFileDescriptor` не переписывается, metadata
  bounded и safe, raw EXIF/XMP/ICC blobs не сохраняются. PNG transparency,
  влияющая на пиксели через `tRNS`, материализуется в RGBA до очистки metadata;
  raw `tRNS` в normalized representation не переносится. Для multi-frame input
  normalized representation содержит первый animation frame. Если APNG имеет
  отдельный default image, не входящий в animation sequence, выбирается следующий
  первый реальный animation frame; для APNG без отдельного default image и других
  animated formats сохраняется обычная семантика первого кадра. Существующий
  factual `frame_count` сохраняется, metadata явно фиксирует scope `first_frame`,
  а warnings сообщают, что representation не покрывает temporal behavior. Такое
  представление не называется полным temporal analysis.
- Audio: lossless signed 16-bit PCM WAV fragments с исходными sample rate и
  channel count, без произвольного resample, mono downmix, gain/loudness
  normalization и silence padding последнего partial fragment. Fragment duration
  берётся из существующей config; spectrogram создаётся только при одновременном
  разрешении config и фактической потребности enabled analyzer. Full decoded audio
  не загружается в Python memory.
- Video: full video не загружается в Python memory. Existing
  `keyframe_interval_seconds` означает интервал periodic sampled representative
  frames, а не codec/I-frames. `sampled_frame` сохраняется как PNG с deterministic
  target timestamp/index; target timestamp не считается factual packet/frame PTS
  без измерения. Video without audio допустимо; audio extraction выполняется
  только при наличии дорожки и необходимости/разрешении representation;
  используемое lossless representation извлечённой video audio track —
  FLAC. Это internal artifact representation, а не external/public schema или
  новое config field.

Нормализованный PNG изображения не наследует исходные метаданные Pillow:
после выбора кадра применяется ориентация EXIF, влияющая на пиксели transparency
материализуется в alpha при преобразовании в RGB/RGBA, после чего унаследованная
`.info` очищается. В сохранённом PNG остаются только пиксели и необходимые
структурные данные. Отдельные фактические параметры исходника и представления,
включая размеры, цветовой режим, `frame_count` и `has_metadata`, сохраняют
прежнюю семантику и не являются исходными EXIF/XMP/ICC-блоками.

---

### 7.5. Внутренние forensic contracts Macro 1

Решения владельца G1–G5 приняты. Производитель новых представлений остаётся
в preprocessing; источник, реестр артефактов, общий бюджет и private worker
transport сохраняют прежнее владение. M1-A реализует типы, декларации,
проверки размеров и координат; M1-B — original image/JPEG producer и numeric reader;
M1-C — общие bounded deterministic image residual kernels; M1-D — source-precision
audio windows и numeric framing/STFT; M1-E — bounded stream/packet/frame timing.
M1-F реализует dense RGB windows и региональное A/V timing mapping.
У четырёх анализаторов, существовавших до Macro 2, новые требования отсутствуют.
`image_jpeg_double_quantization@1.0.0` запрашивает `jpeg_dq_modes`
с указанными ниже зависимостями через существующий механизм.
Публичные схемы, локализация, риск, полнота и YAML не изменяются.

**Требования.** `PreprocessingRequirements.forensic` — immutable `frozenset`
закрытого `ForensicCapability`, объединяемый существующим `AnalyzerRegistry`
только для активного маршрута. Зависимости раскрываются однократно и без дублей:

- image: `original_image`, `image_coordinates → original_image`,
  `jpeg_structure → original_image`,
  `jpeg_coefficients` и `jpeg_dq_modes` требуют `jpeg_structure + image_coordinates`,
  `residual_raster → image_coordinates`;
- audio и video: `audio_precision`, `audio_samples → audio_precision`,
  `audio_spectral → audio_samples`, `stream_timing`,
  `timing_records → stream_timing`;
- только video: `dense_video → stream_timing`,
  `av_timeline → timing_records`.

Старые `audio_spectrogram`/`video_audio_track` сохраняют семантику. Неподходящий
media route отклоняется. Dispatcher принимает original image/coordinates/JPEG
и audio precision/samples/spectral, stream timing/timing records, dense video
и AV timeline demand. Профили реализованных производителей определены
ниже; объединение capabilities не меняет их параметры.

**Факты и идентичность.** В существующем `metadata["forensic"]` резервируется
строго валидируемый JSON `ForensicManifest`, передаваемый строкой без изменения
private transport. Он содержит один SHA-256 исходника, media route и максимум
16 `ForensicRepresentation`. Каждая запись связывает закрытый вид фактов с
`RepresentationProvenance`: producer/version и profile/version, каждый до
64 ASCII-символов без путей. `PreparedMedia.forensic` и `AnalyzerRequest.forensic`
дают типизированную immutable проекцию; отсутствие ключа означает прежний путь.
Parent сверяет SHA-256 с `ValidatedFileDescriptor`, worker — с каноническими
file facts. Числовые descriptor IDs должны присутствовать в переданных artifacts;
реестр дополнительно подтверждает принадлежность каждого opaque ref задаче.
Числовые файлы используют `PreparedArtifact.format="forensic_raw"`; ссылка на
PNG/WAV или другой формат не принимается как raw numeric storage.

Типы включают `OriginalImageFacts`, `JpegHeader`/`JpegComponent`,
`ImageRasterDescriptor`, `JpegCoefficientsDescriptor`, `AudioPrecisionFacts`,
`AudioWindowDescriptor`, `SpectralWindowDescriptor`, `StreamTimingFacts`,
`TimingRecordsDescriptor`, `DenseVideoWindowDescriptor`, `AVTimelineDescriptor`.
Они не содержат выводов о подделке. Original image facts уникальны; координаты
растра и SOF коэффициентов согласуются с ними. Sample windows ссылаются на
precision facts по stream index, spectral windows — на sample artifact ID,
timing records — на stream/time base, dense — на frame artifact того же decode,
AV — на выбранные streams и региональные packet/frame descriptors.
Такие ссылки не являются путями или разрешением произвольного чтения.

**Числовые данные.** `NumericArtifact` описывает opaque ID, положительную shape
ранга 1–4 и закрытый dtype: `|u1`, `<i2`, `<i4`, `<i8`, `<f8`, `<c16`. Формат — raw
C-order, без заголовка, padding, object arrays и pickle; endian задан явно.
Точная длина выводится из shape/itemsize с проверкой произведения до выделения
памяти и должна совпасть с файлом. `AnalyzerRequest.read_numeric` сверяет
descriptor с source-bound manifest, проверяет длину через read-only capability
до чтения и повторно после ограниченного чтения. Массив имеет immutable `bytes`
backing buffer; включить запись через `setflags` невозможно:
одного `frozen=True` или снятого writeable flag у изменяемого владельца недостаточно.

Полные коэффициенты имеют оси `(block_y, block_x, 8, 8)`. Проекция DQ хранит
девять выбранных signed AC в `(block_y, block_x, 9)`. Обе используют порядок SOF,
без применения EXIF. Растр имеет `(y, x, channel)` и явные ориентированные
диапазоны. Audio имеет `(sample, channel)`, абсолютный диапазон source samples
`[start, stop)` и исходный channel order. `<i4` содержит signed codes с младшим
выравниванием (unsigned 8-bit центрируется относительно нуля), `<f8` сохраняет
floating samples без gain/clipping. Resample/downmix и незаявленная потеря
precision запрещены. Source bit depth может быть неизвестна; decoder format
не доказывает effective bit depth. Неизвестный decoder format допускается только
как факт, без sample window; floating decoder требует `<f8`, integer — `<i4`
и не допускает заявленную source bit depth выше 32. Прежний PCM16 остаётся
отдельным представлением.
Spectral имеет `(frame, channel, rFFT-bin)`, явные FFT/hop/window/scaling,
frame range относительно sample window и только полные окна без padding.

Timing использует signed ticks, положительный рациональный `TimeBase` и `None`
для неизвестных фактов. Формат таблиц и покрытие M1-E определены ниже. Dense
RGB24 имеет `(frame, y, x, 3)` и ссылается на frame records **того же decode**:
`decode_operation_id` у pixels и timing обязан совпадать; одного совпадения
ordinal недостаточно. Проверки M1-F определены ниже.
AV mapping содержит точные региональные endpoints в секундах, не sample indices
и не утверждение о непрерывности. Межоконные пробелы не являются наблюдавшимися
разрывами; выводов о drift/synchronization эти дескрипторы не делают.

**Координаты.** `ImageCoordinates` фиксирует native размеры и EXIF 1–8.
Для ориентаций 5–8 oriented width/height меняются местами. Координаты обозначают
границы пикселей `[0,W] × [0,H]`; центр пикселя `(i,j)` равен `(i+0.5,j+0.5)`.
`normalized_bbox(left, top, right, bottom)` преобразует все четыре угла и
возвращает `(x,y,width,height)` в существующем нормализованном пространстве,
без clamp, resize или изменения публичной `Finding` localization. Вырожденные,
нечисловые и выходящие за источник bbox отклоняются. Отсутствующий EXIF даёт 1;
невалидный tag требует явной обработки производителем.

**Ресурсы.** Единственный внутренний владелец потолков —
`preprocessing/_requirements.py`, `ForensicResourcePolicy`. Это начальный hard
safety envelope, не production sampling defaults и не YAML. Значения можно
только ужесточать в пределах согласованных комбинаций; типы, положительность,
сочетания лимитов и переполнение проверяются. Максимальные значения:

| Объект | Потолок и единицы |
|---|---|
| Manifest / numeric artifact | 16 384 UTF-8 байта / 64 MiB на один numeric artifact |
| JPEG | input 32 MiB, 256 markers/scans, 1 MiB marker payload, до `2^22` native padded coefficients для полных плоскостей, до `2^25` для проекции DQ |
| Raster / tiles | `2^22` pixels, 16 tiles до 512×512, halo до 2, временная память residual до 32 MiB |
| Audio | 3 окна до 10 s, до `2^20` samples вместе по каналам на окно, до 192 kHz / 8 channels |
| Spectral | FFT до 4096, hop от FFT/4 до FFT, 8192 time/channel frames, batch до 32 |
| Timing | 3 области, 2 streams, на stream/область 256 packets и 512 frames; всего 4608 records, 1 MiB typed tables, 256 KiB на probe |
| Dense video | 3 окна, до 32 frames и 2 s каждое; RGB24 до 640×360 без upscale, native до 3840×2160 |

`check_artifacts` ссылается на прежние 256 artifacts и **оставшийся**
`_GeneratedArtifactBudget`; второго бюджета нет. Count включает старые и новые
файлы, preflight не резервирует байты, каждая будущая запись всё равно использует
`open_output`. Общий manifest вместе со старой metadata остаётся в прежних
32 768 байтах worker request. Новый закрытый payload не допускает arbitrary
recursive metadata/raw EXIF/raw ffprobe JSON, путей и массивов; ответы worker
по-прежнему ограничены 65 536 байтами. Числовые данные не входят в response или
`raw_metrics`. Потолки данных не заменяют remaining timeout и контроль native RSS.

**Bounded media timing (M1-E).** Производитель `ffprobe_timing/1`, профиль
`bounded_packets_frames/1`, реализован в private `_media_tools.py` и подключён через
существующий `_FFmpegPreprocessingTool`. `stream_timing` запрашивает только факты;
`timing_records` дополнительно создаёт packet records и video decoded-frame
records. На video route выбираются первые video и audio streams; на audio route —
первый audio stream. Отсутствующая audio track не является ошибкой. Audio frame
records этим профилем не создаются. Аудио sample windows остаются представлением
M1-D; timing-only demand не вызывает `audio_precision`/`precision_window`.

`StreamTimingFacts` сохраняет stream index, media kind, `time_base`,
`start_pts`/`duration_ts` как `start_tick`/`duration_ticks`, а также отдельные
`declared_start`/`declared_duration` из decimal seconds в виде точных рациональных
чисел. Declared seconds не заполняют неизвестные наблюдаемые timestamps.
`avg_frame_rate`/`r_frame_rate` используют отдельный `TimingRate`: точную
рациональную частоту в кадрах в секунду без метода `seconds(ticks)`. `TimeBase`
остаётся типом секунд на tick и не принимается вместо `TimingRate` или наоборот.
`0/0`, `0/1`, `N/A` и отсутствующие rates дают `None`; отрицательные и прочие
невалидные rates отклоняются. Невалидный time base также отклоняется.
Rates не доказывают CFR. Оба типа имеют положительные целочисленные компоненты до
`2^31-1`; остальные рациональные значения — signed numerator до `2^63-1`
по модулю и положительный denominator до `2^63-1`. `TimeBase.seconds(ticks)`
возвращает `Fraction(ticks * numerator, denominator)` без float arithmetic.
SHA-256 source проверяется повторно потоково; manifest связывает записи с source,
generic records обязаны сохранять provenance соответствующего stream.
Dense records имеют отдельную роль; их provenance обязан совпадать с привязанными
pixels и профилем `ffmpeg_dense/1`, `rgb24_bilinear/1`.
Raw probe JSON, tags и stderr не сохраняются.

`TimingRecordsDescriptor` ссылается на таблицу `<i8`, `(record_count, 9)`:

`purpose=generic` обозначает обычный M1-E producer с
`stop_reason=packet_budget_or_eof`. `purpose=dense` разрешён только для frame rows
до 32 записей с `stop_reason=dense_limits_or_eof`. Роль входит в ключ уникальности
`(stream_index, region, record_kind, purpose)`, поэтому записи обоих producers
могут сосуществовать. Несогласованные role/stop semantics отклоняются.

| Столбец | Наблюдение |
|---|---|
| 0 | PTS ticks |
| 1 | DTS ticks; у frames — `pkt_dts`, если ffprobe его сообщил |
| 2 | `duration`: packet duration для packet rows, frame duration для frame rows |
| 3 | Локальный ordinal в выбранной области и stream |
| 4 | Validity mask, биты 0–6 соответствуют столбцам 0, 1, 2, 5, 6, 7, 8 |
| 5 | Отдельный `best_effort_timestamp` у frame rows |
| 6 | Отдельный `pkt_duration` у frame rows |
| 7 | Наблюдение `key_frame`: 0 или 1 при установленном validity bit |
| 8 | Picture type: I=1, P=2, B=3, S=4, SI=5, SP=6, BI=7; иные неизвестны |

При отсутствии значения хранится 0 с очищенным validity bit. PTS не подменяется
DTS или best-effort timestamp. Packet ordinal — порядок demux выбранного stream
в данном probe, не глобальный ordinal файла. Frame ordinal — порядок **выдачи**
декодером, не утверждение о coded-picture decode order. B-frame reordering,
немонотонные/повторные PTS и DTS != PTS сохраняются без исправления и без выводов.
Packet flags не сохраняются. Frame records получают отдельный
`decode_operation_id`; их нельзя связывать с существующими sampled PNG,
полученными другим decode. Writer и `AnalyzerRequest.read_numeric` проверяют
форму, маски, отсутствие значений при сброшенном бите, ordinal, длительности,
allowlist key/picture и соответствие endpoints/coverage данным. Reader сохраняет
immutable bytes backing; malformed typed artifact отклоняется через `ValueError`.

План содержит до трёх номинальных двухсекундных интервалов в stream ticks:
начало, середина и конец по declared duration. При неизвестной duration выбирается
только начало. Совпадающие и перекрывающиеся кандидаты объединяются в их
интервальное объединение, включая транзитивные перекрытия; объединённая область
может быть длиннее номинальных двух секунд. Например, при duration 3000 ticks
и nominal window 2000 ticks результат — один интервал `[0, 3000)`. Для него
создаётся одна пара packet/frame probes, без дополнительных областей ради
сохранения меток кандидатов. Пределы числа записей, байтов и процессов не меняются.
Неизвестный start даёт нулевую **запрошенную** позицию, не нулевой измеренный
timestamp.
`requested` сохраняет точные `[start, stop)` ticks. В argv seek округляется вниз
до микросекунды; фактический seek не считается точным.

Каждый probe использует `-read_intervals start%+#N`: N=256 для packets,
N=512 для video frames. Это ограничение числа **входных пакетов**, а не обещание
числа кадров или конца временного интервала. Выходные frame records отдельно
проверяются на предел 512. Все полученные записи сохраняются, включая seek
preroll и записи за nominal stop; таблица не обрезается молча. `first_tick` и
`last_tick` — PTS первой и последней строки, включая `None` при неизвестном PTS;
их порядок не исправляется. `record_count` выводится из shape, для пустого
результата равен 0: `data=None`, без фиктивного numeric artifact.

`coverage=empty` означает отсутствие записей, `unknown` — неизвестный PTS хотя бы
одной строки, `partial` — наблюдаемый временной envelope не охватывает весь
requested interval. `envelope` означает только охват границ через min PTS и max
PTS+известная duration; он **не доказывает полноту, отсутствие внутренних пробелов
или непрерывность**. Точные строки позволяют потребителю оценивать покрытие
отдельно. `stop_reason=packet_budget_or_eof` честно сохраняет неоднозначность:
ffprobe не сообщает, достигнут ли лимит входных пакетов или EOF. Более точная
причина не выдумывается. Разница requested/observed start доступна явно;
межоконные пробелы не становятся наблюдениями разрыва и не дают full-file verdict.

Используется прежний `run_bounded_process`: argv без shell, протокол `file`,
allowlist полей, один decoder thread, timeout `min(15 s, remaining budget)`,
stdout/stderr до 256 KiB каждый, concurrent drain, reap и cleanup safety barrier.
Проверка count, worst-case bytes и оставшегося общего artifact budget выполняется
до packet/frame probes; каждая запись идёт через прежний registry/open_output.
Потолки `ForensicResourcePolicy` не меняются. Также действует предел 16 manifest
representations, включая M1-D; слишком большой объединённый demand отклоняется,
не расширяет лимиты. Native geometry проверяется по stream header до frame probe;
это не hard OS RSS quota и не защита от всех изменений геометрии внутри codec.

Безопасные внутренние phases различают `timing_unsupported_*`,
`timing_malformed_rational`, malformed stream/probe/records/artifact,
`timing_probe_malformed_media`, decoder/diagnostic failure, timeout, overflow,
record count/preflight/artifact resource rejection и process infrastructure failure.
Неподтверждённый reap сохраняет существующий cleanup barrier. Неполное покрытие —
типизированный факт, не Finding и не изменение risk/completeness. Анализаторы
`video_timestamp_consistency` и `video_audio_timing_consistency` не реализованы.

**Dense video и A/V timing M1-F.** Производитель `ffmpeg_dense/1`, профиль
`rgb24_bilinear/1`, создаёт один FFmpeg decode на объединённую область M1-E.
`DenseVideoWindowDescriptor` хранит opaque pixel ID, shape, native dimensions,
`pixel_format=rgb24`, `geometry_profile=coded_grid_bilinear_no_upscale`, ссылку
на frame table и общий `decode_operation_id`. Source SHA-256 и producer/profile
принадлежат representation/manifest. Requested interval, observed endpoints,
число кадров, ordinals, time base и coverage доступны через связанные timing facts.
Dense-only demand не запускает generic packet/frame probes. Если одновременно
запрошены `timing_records` или `av_timeline`, обычные M1-E probes выполняются
независимо и сохраняют прежние budgets, coverage и профиль. Они не используются
для привязки pixels. Dense records используют отдельные IDs `dense_timing_*`;
manifest запрещает generic pixel binding, provenance swaps и orphan dense timing.

Raw RGB24 — C-order `(frame, height, width, 3)`, `|u1`, без заголовка/padding.
До процесса рассчитывается `32 * width * height * 3` для stdout. Registry владеет
pixel artifact до открытия writer; запись потоковая через общий artifact budget.
Существующий immutable numeric reader проверяет точную длину, source binding и
opaque ID; pixels и raw stderr не попадают в metadata/worker JSON.

Dense demand использует отдельную детерминированную политику
`minimax_uncovered_gap/1` (M8-R2H); generic M1-E regions не меняются.
При известной положительной длительности `T` в ticks и размере окна `w`
(две секунды, округлённые вниз, минимум tick) число окон
`k=min(3,ceil(T/w))`. Если `T<=k*w`, границы равны `S+floor(i*T/k)`:
короткая шкала разделяется без overlap и без потери хвоста объединённого запроса.
Иначе `g=T-k*w`, начало окна i равно
`S+i*w+floor((i+1)*g/(k+1))`. Ненаблюдаемый requested остаток распределён
между всеми `k+1` пробелами, включая оба края. На длинном видео это уменьшает
максимальный requested gap, но оставляет ненаблюдаемыми начало и конец.
Политика не использует содержание, результаты или edit labels. Unknown/zero
duration даёт только начальный запрос, без заявления известной длительности.
Start сохраняется в signed ticks; при отсутствии declared start нулевой
fallback является только координатой запроса, не измеренным source PTS.
Каждый decode по-прежнему ограничен двумя секундами и 32 output frames;
фактический span может быть короче запроса, особенно при высоком FPS.
Seek округлён до микросекунды; `-copyts`, `-seek_timestamp 1`, `-noaccurate_seek`
сохраняют исходную шкалу, preroll отбрасывается по ticks. Последовательные `trim`
ограничивают время и число кадров до showinfo/rawvideo, `-frames:v 32`
дополнительно ограничивает muxer. Предел времени округляется вниз до целых ticks
(минимум один tick для грубой базы).

Native header ограничен 3840×2160. Масштаб `min(1, 640/W, 360/H)` вычисляется
рационально; выходные размеры округляются вниз, минимум один pixel. Bilinear
resize сохраняет пропорции coded pixel grid с округлением меньше pixel,
без upscale, autorotate и произвольного stretch. Display aspect/SAR и rotation
не применяются. Соответствие границ output/native задаётся отношениями `W/w`
и `H/h`; выходные координаты не выдаются за native. Размеры каждого decoded
кадра проверяются по native showinfo, изменившаяся geometry отклоняется.

Два именованных showinfo в **одном** filtergraph наблюдают кадр до и после resize.
Строгий allowlist проверяет базу времени, ordinal, PTS, доступную duration,
key/picture, geometry и RGB format; timing поля обязаны совпадать до/после.
База FFmpeg обязана совпадать с M1-E stream time base, без округления timestamps
через float/rescale. DTS, отдельные best-effort/pkt-duration не сообщаются showinfo
и остаются отсутствующими; PTS — наблюдение output AVFrame этого decode.
B-frame reordering не является ошибкой. Для каждого RGB frame сверяется Adler-32
с checksum showinfo (начальное значение 0); это проверка соответствия байтов,
не криптографическая идентичность. Длина rawvideo должна точно совпасть с числом
принятых records; partial bytes, missing/extra/malformed diagnostics отклоняются.

Переиспользуется bounded runner: argv без shell, `file` protocol, один decoder/
filter/output thread, timeout `min(30s, remaining budget)`, concurrent stdout/
stderr drain, terminate/reap и прежний unresolved-process cleanup barrier.
Stderr ограничен 256 KiB и не сохраняется; allowlisted служебные строки
отбрасываются. Всего до 96 RGB frames (66 355 200 bytes при 640×360), плюс timing
tables; действуют прежние 256 artifacts, 16 representations, 16 KiB manifest и
оставшийся общий byte budget. Preflight учитывает pixels, generic и dense timing
вместе. Слишком большой совместный demand отклоняется до record/decode операций,
без сокращения generic observations: например, три региона обоих streams плюс
dense и AV mapping требуют 18 representations при потолке 16.
Checksum reader держит один RGB frame, parser — ограниченный stderr и максимум
64 showinfo observations, Nx9 table до 32 строк. Native decoder RSS и keyframe
preroll CPU не объявляются hard-limited Python accounting; общий deadline действует.
Правила допуска совместной forensic работы определены ниже в разделе M1-G.

**Temporal coverage в результатах M8-R2H.** Четыре video analyzers добавляют
bounded объект `raw_metrics.temporal_coverage` без изменения схемы `AnalysisResult`.
Он не переопределяет `AnalysisCompleteness.coverage_ratio`: завершение всех
применимых анализаторов не означает покрытие всей временной шкалы.
Dense analyzers сохраняют policy identity, declared stream duration/origin,
requested windows, observed PTS (до 96 значений, `null` при неизвестном),
time bases, frame counts, `frame_cap_reached`, producer stop reason,
unique observed PTS count и число строго возрастающих соседних PTS-пар.
PTS не является уникальной идентичностью native frame, поэтому
`unique_native_frame_count=null` с явной причиной.

`observed_pair_envelope_span_seconds` — длина объединения временных оболочек
измеренных соседних output-frame пар, не свидетельство декодирования каждого
native кадра/перехода между ними. Unknown и non-increasing PTS разрывают такую
поддержку; разные окна не сшиваются. Дополнение этих оболочек относительно
declared stream extent даёт `unobserved_pair_support_intervals_seconds` и
`maximum_uncovered_pair_support_gap_seconds`. При неизвестной/противоречивой
шкале оба поля `null`, причина сохраняется. Сводные секунды производны от
исходных integer PTS/time base; их исходная точность остаётся аудируемой.
`timeline_window_budget_limited` сообщает о превышении суммарного оконного span;
`frame_cap_reached` означает достижение count, не доказанную причину остановки.
`exhaustive_native_frame_coverage=false` не превращает bounding envelope в
заявление full-file coverage. Неполное покрытие не создаёт Finding или score 0.

Legacy `video_sampled_frame_quality` сохраняет до 120 target timestamps,
фактическое число обработанных PNG и declared duration, но без измеренных
source PTS оставляет observed span/gaps/max gap неопределёнными. Его прежний
`compared_adjacent_pair_count` означает соседние sampled PNG, а не соседние
native frames. Новая аннотация не меняет сравнение pixels или Findings.

Для трёх dense-video IDs входной version guard ансамбля допускает ровно
`1.0.0` и `1.1.0`; состав evidence families, формулы и коэффициенты прежние.
Historical scoring verifier признаёт только точную обратную проекцию этого
guard на прежний текст вместе с ранее разрешёнными AASIST/F01 проекциями:
полный исторический SHA остаётся `0b022e995316fecde23b7afbbeb2f32bb836e7bc973fdd3d0ed86c6fc06a2a1b`.
Неизвестная версия/ID, изменение predicate, дубликат guard или любая другая
правка scoring source отклоняются. Это не разрешение tuning.

Безопасные phases различают `dense_unsupported_stream`, geometry/time-base/timestamp,
`dense_malformed_media`, `dense_decoder`, `dense_timeout`, stdout/stderr overflow,
partial frame, pixel/timing count, checksum, malformed timing и resource rejection.
Пустое dense окно даёт `dense_empty_coverage`; неполное непустое окно сохраняет
M1-E coverage и `stop_reason=dense_limits_or_eof`, без выдуманной причины остановки.
Частичные файлы сохраняют lifecycle ownership для штатной cleanup/barrier логики.

`AVTimelineDescriptor` (`av_timing/1`, `regional_endpoints/1`) не создаёт numeric
artifact. По stream index он связывает независимые time bases и declared starts
из `StreamTimingFacts`, отдельно от наблюдаемых endpoints. До трёх `AVTimingRegion`
сопоставляют только `purpose=generic` audio packet и video frame descriptors по
номеру области; добавление dense demand не меняет mapping. Интервалы
каждого stream остаются независимыми и явно доступны в descriptors.
`TimelineTime` хранит exact seconds через Fraction: signed numerator до `2^127-1`,
положительный denominator до `2^62-1`. Это вмещает произведения M1-E ticks/base.
Offsets — `audio_first - video_first` и `audio_last - video_last`; это разницы
независимо выбранных endpoints, **не** измеренный lip-sync или одновременность.
Manifest повторно вычисляет mapping и отвергает несогласованные факты.

Applicability различает `available` (оба stream), `missing_audio`, `missing_video`,
`missing_both`; отсутствие нужной дорожки для mapping не является failure.
Coverage каждого региона сохраняет `empty`/`unknown`/`partial`/`envelope`, отсутствие
регионального descriptor — `None`; неизвестный endpoint/offset остаётся `None`.
Timestamp resets и раздельные окна не сортируются в глобальную временную шкалу.
Интерполяции, глобального affine mapping, continuity/sync verdict и Findings нет.
Dense и AV demand не активируют precision audio, sample windows или STFT.

**M1-G: совместные ресурсы и допуск.** Потолок 16 representations сохраняется
как независимый предел размера графа и количества производимых представлений,
а не как оценка RSS. Для длинного A/V источника: 2 stream facts +
3 × (video packet + video frame + audio packet) + 3 × (dense timing + RGB) +
1 AV mapping = **18**. Generic и dense timing не являются устранимым дубликатом:
у них разные decode, purpose и coverage. Эта комбинация отклоняется
`resource_limit/timing_preflight` до generic record probes и dense decode;
автоматического удаления окон или изменения generic coverage нет.
При дополнительном audio spectral demand верхняя композиция достигает
18 + 1 precision + 3 samples + 3 spectra = 25 и также не поддерживается.
Сохранение 16 намеренно ограничивает совместную работу; транспорт сам по себе
не вынуждает менять этот предел. Замеры layout и памяти приведены в M1-G ROADMAP.

Счётчик representations не заменяет остальные проверки: 256 generated artifacts,
16 KiB JSON manifest, размеры каждого numeric descriptor, aggregate timing rows,
remaining task byte budget и workspace preflight проверяются независимо.
Три максимальных dense окна требуют 66 355 200 RGB bytes, дополнительно к timing
и уже созданным legacy/audio artifacts. Каждая запись повторно проверяет общий
byte ledger; предварительная оценка не является резервированием. Ledger учитывает
максимальные записанные extents монотонно: truncate, failed write и cleanup не
возвращают бюджет для повторного расходования внутри той же задачи. После cleanup
файлы удалены; ledger заканчивает жизнь вместе с задачей, это не общий пул памяти.
Audio и timing producers выполняются последовательно, поэтому отказ следующего
producer может следовать за уже завершённой bounded работой предыдущего.

При непустом forensic demand `PreprocessingDispatcher.prepare` допускает максимум
**две** одновременно активные операции на Python interpreter. Политика фиксирована,
внутренняя, без YAML и очереди ожидания: третий вызов получает
`resource_limit/forensic_concurrency` до вызова preprocessor. Внутри каждого dispatch
native children запускаются последовательно. Слот освобождается при success,
обычной ошибке, timeout и `BaseException`, если child safety подтверждена.
Неподтверждённый child переносит владение слотом в cleanup barrier; слот удерживается
до успешного `try_confirm_safe`, повторное подтверждение не освобождает его дважды.
Если barrier больше не обслуживается, слот остаётся занят ради безопасности.
Допуск не ждёт свободного слота; подтверждение barrier использует прежнюю bounded
terminate/kill/reap процедуру. Это не межпроцессный или системный semaphore.
Прямые вызовы private kernels/tools и legacy dispatch без forensic demand этим
механизмом не ограничены.
Жёсткой OS RSS quota нет; process isolation, deadlines, размеры и этот допуск
не дают гарантии общего native working set для нескольких Python processes.

После сборки forensic manifest preprocessing проверяет **весь** metadata envelope
в UTF-8 compact JSON (`ensure_ascii=False`, `allow_nan=False`) до возврата
`PreparedMedia`: не более **32 768 bytes**, включая escaping вложенного manifest,
legacy fields и timestamps. Ровно предел допустим; превышение даёт
`resource_limit/forensic_metadata_limit`, сохраняя lifecycle ownership файлов.
Это исключает поздний отказ только на worker transport для такого результата.
Особенно важно, что legacy codec/container strings не имеют отдельной длины в
domain model. Предел manifest 16 384 bytes сам по себе не доказывает размер envelope.
Worker response 65 536 bytes и canonical result 65 509 bytes остаются отдельными
ограничениями: preprocessing metadata не копируется в результат анализа.

Shared runner требует конечный положительный timeout до создания child.
При одновременных failures execution interruption сохраняет приоритет; interruption
при close переносит unresolved barrier. Затем приоритет имеют termination и
stdout/stderr read либо sink write failures; далее close failure, затем прочая
execution failure (timeout/overflow/wait). Обе трубы закрываются, stdout/stderr
phase сохраняется, private output в текст ошибки не переносится. Runner не
перепроектирован; исходный cleanup barrier по-прежнему запрещает unsafe cleanup.

**Residual kernels.** M1-C добавляет только private числовой слой в
`preprocessing/_media_tools.py`; producer `residual_raster`, новый analyzer,
Finding и постоянный derived artifact этим не создаются. Входной raster имеет
dtype `uint8` и форму `H×W`, `H×W×1`, `H×W×3` RGB или `H×W×4` RGBA. Strided
raster допустим, но каждая выбранная область копируется в C-order buffer с
immutable `bytes` backing. До чтения области проверяются общий raster до `2^22`
pixels, tuple из 1–16 прямоугольных core-областей до 512×512, их принадлежность
raster и halo 0–2. У границы источника недостающий halo достраивается правилом
`reflect` NumPy, эквивалентным `BORDER_REFLECT_101`; сохранённая tile shape равна
`(core_height + 2*halo, core_width + 2*halo[, channels])`.

Luminance сохраняет полный halo, имеет C-order little-endian `float64`, диапазон
`[0, 255]` и ту же пространственную shape. Для grayscale значения только
переводятся в `float64`; RGB использует фиксированное
`0.299 R + 0.587 G + 0.114 B`. В RGBA alpha полностью игнорируется: он не
маскирует RGB и не становится числовым сигналом. Smoothing использует только
нормированные separable binomial kernels 3×3 (`[1,2,1]/4`) и 5×5
(`[1,4,6,4,1]/16`); required halo равен соответственно 1 или 2. High-pass
равен `luminance - smoothing`. Горизонтальная и вертикальная производные —
центральные разности `[-0.5, 0, 0.5]` с halo 1. Все три операции возвращают
ровно core shape и исходную oriented coverage; padding внутри kernels не
выполняется. Диапазоны результатов: smoothing `[0,255]`, high-pass
`[-255,255]`, производные `[-127.5,127.5]`.

Локальная robust summary над одной core-plane содержит только `sample_count`,
median, unscaled median absolute deviation и квартиль 25/75 с linear
interpolation. Это числовые наблюдения без порогов и forensic labels. Все
числовые входы и результаты конечны; `NaN`/`Inf`, иной dtype/shape, mutable
backing и недостаточный halo отклоняются. Возвращаемые arrays имеют immutable
`bytes` backing, поэтому включить запись через `setflags` нельзя. Фиксированные
ядра, порядок NumPy reduction (`optimize=False`) и отсутствие RNG обеспечивают
повторяемый результат для одинакового входа независимо от thread timing.

Память проверяется через тот же `ForensicResourcePolicy` до вычисления. Для
tile extraction оценка peak равна сумме retained output bytes плюс крупнейшая
временная tile; luminance учитывает две float64 planes для grayscale и три для
RGB/RGBA вместе с immutable copy; smoothing — две core planes, residual — три,
две производные и robust summary — по четыре. Каждая оценка обязана быть не
больше 32 MiB. Полноразмерная float64-копия raster не создаётся: численные
операции выполняются только над выбранными tiles, а память исходного целого
uint8 RGB/RGBA raster учитывается отдельно. Arrays не передаются через worker
response, metadata или `raw_metrics`.

**Source-precision audio (M1-D).** Производитель `ffmpeg_audio/1`, профиль
`precision_windows/1`, работает только по demand для первого audio stream в
audio/video source. Старые PCM16, fragments и rendered spectrogram не меняются.
Source SHA-256 повторно проверяется потоково. Bounded ffprobe запрашивает только
allowlist stream fields; raw JSON, теги и stderr не входят в manifest.
`codec`, `sample_rate`, `channels`, `declared_sample_format`,
`declared_channel_layout`, `declared_bits_per_sample`,
`declared_bits_per_raw_sample`, duration/start — заявления stream/container.
`source_bits` сохраняет declared raw bits, иначе declared bits; это не effective
bit depth. Нулевое/отсутствующее число bits означает неизвестное значение.
`decoder_format`, `decoder_storage_bits`, `decoded_planar`,
`decoded_sample_rate`, `decoded_channels`, `decoded_channel_layout` наблюдаются
через `ashowinfo` в том же decode, до преобразования в raw output. Format,
rate/channels и layout обязаны оставаться постоянными; rate/channels должны
совпадать с probe. Неизвестный/s64 формат не создаёт precision windows.

Decode выполняется bounded input seek/duration, `asettb=1/sample_rate`
(только единицы timestamps), `atrim=end_sample=N`, `dither_method=none`, без
resample/downmix/gain/dither/padding. Packed и planar `u8/s16/s32/flt/dbl`
преобразуются в interleaved raw `<i4` или `<f8`. Integer FFmpeg output s32
выравнивается вправо: сдвиг 24 для u8 (центрирование относительно 128), 16 для
s16; для s32 — `32 - declared_bits_per_raw_sample`, если поле известно,
иначе 0. Перед сдвигом проверяется, что все удаляемые биты нулевые; потеря
точности запрещена. `integer_right_shift` записывает преобразование, а
`decoder_storage_bits` остаётся шириной декодера (PCM24 обычно s32).
Float32 расширяется точно до float64; float64 не сужается, значения вне
`[-1,1]` сохраняются, NaN/Inf отклоняются.

Начальный профиль выбирает начало, середину и конец по declared duration,
ограничивая каждое окно `min(10*rate, floor(2^20/channels))` samples/channel.
Совпадающие/перекрывающиеся кандидаты объединяются, если union помещается в
предел окна; иначе уже покрытый prefix отбрасывается. Не больше трёх окон.
Seek/duration — только запрос: `requested_samples` хранится отдельно.
`samples` — фактический диапазон на sample timeline относительно первого
наблюдавшегося decoded sample начала stream. `first_sample_pts` сохраняет
наблюдавшийся signed PTS в единицах `1/sample_rate`; исходное время равно
`first_sample_pts/sample_rate`. Все frame PTS внутри окна должны образовывать
непрерывную последовательность; их sample counts должны точно совпасть с
raw byte length. Отличающийся start/короткий output не подменяется requested
coverage; пустой output отклоняется. Пробелы между окнами не являются
наблюдавшимися разрывами аудио. Разные форматы между окнами отклоняются.
Facts-only demand декодирует один sample и не создаёт numeric artifact.
Samples обязаны сохранять provenance identity соответствующих precision facts.

**Numeric framing/STFT (M1-D).** Числовой слой `_media_tools.py` принимает только
immutable bytes-backed C-order `(sample, channel)` `<i4`/`<f8`, проверяет policy
и finite values до вычисления. Framing возвращает read-only strided view
`(frame, channel, sample)` без копирования перекрывающихся окон. Frame j начинается
в `j*hop`; число полных frames равно `max(0, 1+floor((N-n_fft)/hop))`.
Coverage заканчивается на `(frames-1)*hop+n_fft` либо 0 при отсутствии frames;
`dropped_tail_samples` явно сохраняет остаток. Padding/centering отсутствуют.

`hann` означает только periodic Hann: `w[k]=(1-cos(2*pi*k/N))/2`,
`k=0..N-1`. Первый коэффициент 0, последний обычно не 0; для N=1 результат
`[0]`, для N=2 — `[0,1]`. Rectangular window отдельно означает единичные веса.
NumPy rFFT использует `norm="backward"`: forward transform без нормирования,
bin k соответствует `k*sample_rate/n_fft`, k=0..floor(n_fft/2).
Каналы независимы, frame time — начало frame, без half-window offset.
Complex output `<c16`; magnitude `abs(FFT)` и power `abs(FFT)**2` имеют `<f8`.
Нет doubling, amplitude correction или bandwidth normalization; power не PSD.
Результаты конечны и имеют immutable bytes backing. Descriptor spectral data
имеет оси `(frame, channel, bin)`, frame ordinals относительно sample artifact.

Demand `audio_spectral` применяет профиль `numpy_stft/1`,
`hann4096_hop1024/1`: magnitude, n_fft=4096, hop=1024, batch=16.
Окно короче 4096 samples не создаёт spectral artifact: sample coverage остаётся
доступной, полных spectral frames нет. Kernels допускают другие bounded FFT/hop,
window/scaling, но demand не вводит конфигурационных полей. Ни full-file STFT,
ни матрицы в worker JSON не создаются. Совокупный размер raw artifacts заранее
проверяется против оставшегося общего бюджета (float64 worst case для samples),
каждая запись идёт через register-before-write и `open_output`.
Framing/rFFT проверяют `n_fft<=4096`, `ceil(n_fft/4)<=hop<=n_fft`,
8192 time/channel frames и batch<=32. Оценка временной памяти пакета:
`batch*channels*(16*n_fft+64*(floor(n_fft/2)+1))`, не больше существующего
32 MiB workspace ceiling policy; учтены float64/complex128 и immutable copies.

FFmpeg/ffprobe используют прежний `run_bounded_process`: allowlisted argv без
shell, stdout до точного объёма окна, stderr/probe до 256 KiB, timeout
`min(remaining, configured, 30s)` для decode и 15s для probe; overflow/timeout
возвращаются только после reap, unresolved process передаёт cleanup barrier.
Seek/preroll и native allocations не являются hard OS RAM quota.
Ошибки различаются внутренними phases `audio_precision_unsupported_format`,
`audio_precision_malformed` (probe schema), `*_malformed_media` (явный invalid-data
ответ декодера), `audio_precision_*_decoder` (прочий отказ декодера), `*_timeout`,
`*_overflow`, `audio_precision_preflight`, `audio_precision_observation_mismatch`,
`audio_precision_empty_window`. Malformed numeric artifact отклоняется reader
по identity/shape/dtype/exact length/finite values. Findings не создаются.

В audio producer `resource_limit/audio_precision_preflight` относится только к
явным проверкам audio policy, диапазона planned sample count и aggregate spectral
frames. Count/byte ledger сохраняет `resource_limit/audio_precision_artifacts`.
Неожиданный `ValueError` при построении окон, descriptors, STFT или audio manifest
даёт `invariant/audio_precision_invariant` с очищенным текстом ошибки.
При окончательной сборке AV manifest превышение representation count сохраняет
`resource_limit/forensic_manifest_limit`; остальные ошибки его валидации дают
`invariant/forensic_manifest_invariant`. Зарегистрированные файлы сохраняют
lifecycle ownership; классификация timing/dense producer не меняется.

**Preflight JPEG.** `JpegHeader.preflight` работает только с малыми
типизированными SOF facts, до вызова native decoder: размеры 1–65535, 8-bit
baseline/progressive, 1–4 уникальных components, sampling factors 1–4,
до 10 blocks/MCU, без дробных отношений максимального sampling factor.
Для компонента размеры блоков равны
`ceil(W*h/(8*max_h)) × ceil(H*v/(8*max_v))`.
Native оценка округляет оба измерения до полного MCU:
`ceil(W/(8*max_h))*ceil(H/(8*max_v))*64*sum(h*v)`.
Ограничение применяется к padded allocation, а не только к выдаваемым planes;
объём выходных плоскостей и native 16-bit coefficient bytes учитываются отдельно.
Это не оценка всего RSS: source copy, markers, native overhead и временные
копии измерены отдельно в M1-B; совместные измерения и допуск описаны в M1-G.

M1-B реализует минимальный bounded marker/header parser: проверяет SOI,
длины сегментов, SOF0/SOF2 и component/table IDs, лимиты scans/markers/payload,
доходит до EOI с учётом byte stuffing/restart markers, отвергает DNL/смену геометрии,
неподдерживаемые coding modes и неоднозначные переопределения таблиц. Entropy
decoding собственным кодом не реализуется. Проверяется тот же controlled source,
который затем передаётся child; размер ограничен также Stage 3 input budget.
До успешного preflight `pyjpegio` вызывать нельзя. В runtime установлен точный
`pyjpegio==0.3.0`. DQT IDs могут быть разреженными; до четырёх таблиц по 64
положительных значения хранятся в natural 8×8 row-major порядке с precision
8/16. SOF0 допускает только 8-bit DQT. Повторный SOF, повторный DQT ID, DQT после
начала scans, неподдерживаемый SOF, missing EOI и любые trailing bytes отвергаются.
DHT допускает штатную progressive-переустановку; SOS проверяет selectors,
спектральные диапазоны и последовательность initial/refinement scans. APP/COM
не интерпретируются parser и ограничены общим marker payload budget.

`OriginalImageFacts` фиксирует фактические source mode, native dimensions,
нормализованные dimensions, выбранный source frame (включая APNG default image),
валидный EXIF orientation и факт применения преобразования. Отсутствующий EXIF
означает identity mapping; невалидный/непрочитанный — `orientation=None`, без
доказанного преобразования. Такой mapping не позволяет вычислять bbox.
Преобразования 1–8 действуют над pixel edges, центры — `(i+0.5,j+0.5)`.
Нормализованный PNG сохраняет прежний Pillow pipeline; JPEG coefficients остаются
в native coordinates. Non-JPEG даёт original facts с `jpeg=None`, без child.
Producer/profile версии original facts — `fakedetector/1`, `original_image/1`;
коэффициентов — `pyjpegio/0.3.0` с профилем `jpeg_coefficients/1` (все 64 значения
блока, int32) либо `jpeg_dq_modes/1` (девять AC DQ-HIST-1, int16). SHA-256 перечитываемого
controlled source проверяется в parent и повторно в child.

**Недоступность отдельного представления JPEG.** Оба процесса проверяют оценку
MCU до native decode. Для запроса полных плоскостей потолок составляет 2^22 слотов,
для девяти AC — 2^25. При совместном запросе допустимые полные плоскости обслуживают
оба потребителя. Если бюджет полной плоскости превышен, в manifest фиксируется
`jpeg_coefficients_unavailable="coefficient_budget"`, а проекция DQ проверяется
отдельно. Превышение предела самой проекции обозначается `dq_mode_budget`.
Для входов, которым прежде не предоставлялись полные коэффициенты из-за
предела 2^22, admission DQ также сравнивает точный размер проекции с остатком
общего бюджета после записи PNG. При нехватке места до регистрации или
записи нового файла manifest получает `dq_artifact_budget`. Предупреждение
сообщает нужный объём и остаток в байтах. DQ получает `not_applicable`
с причиной `jpeg_coefficients_artifact_budget`. При превышении предела
MCU код причины — `jpeg_coefficients_coefficient_budget`. Валидатор сверяет
границы SOF для каждого основания. Учет фактических байтов принадлежит
preprocessing. Некорректный JPEG, ошибки декодера, timeout и нарушения
бюджета при резервировании или записи сохраняют обработку отказа.

Private child работает с ASCII basename `source` в существующем controlled cwd,
без aliases и изменения cwd родителя. На Windows запускается реальный CPython
`sys._base_executable`, с `__PYVENV_LAUNCHER__=sys.executable` для сохранения venv:
PID, которым владеет runner, должен быть PID декодера, а не venv redirector.
`-I`, `shell=False`, `stdin=DEVNULL`; из окружения сохраняются только
`SystemRoot/WINDIR/TEMP/TMP`, явно задаётся `OPENBLAS_NUM_THREADS=1`.
`run_bounded_process` одновременно дренирует stdout/stderr по ≤4096 байт,
использует минимум из 30 s и remaining budget, подтверждает reap и сохраняет
cleanup safety barrier при неразрешённом владении. Ответ protocol v1 содержит
только version, `status="clean"`, source SHA-256; принимается точная форма.
Native stderr при успешном exit означает `jpeg_native_warning` и отказ;
ненулевой exit/crash — `jpeg_native_error`, timeout — `jpeg_native_timeout`,
overflow — `jpeg_native_output`, неверный ответ — `jpeg_native_protocol`.
Raw stderr и exception text не сохраняются; warnings не становятся Findings.

До запуска child регистрируются `jpeg_component_N.raw`, каждый полностью
заполняется через общий `open_output`: весь физический объём учтён заранее.
Child проверяет существующие ordinary files и их точную длину, затем перезаписывает
только фиксированные mmap extents. Для каждой plane проверяются geometry,
integer dtype и диапазон целевого типа до преобразования. Запись идёт по
одному block row без полной транспонированной копии. Parent повторно сверяет
длины. Частично записанные файлы остаются под прежним lifecycle cleanup.
Только явный запрос полных коэффициентов или проекции DQ включает child; состав каталога
определён в `PROJECT.md` §6.10.
G2 сохраняет NumPy/OpenCV без SciPy; G3 — hybrid precision facts/windows;
G4 размещает timing/ffprobe в preprocessing и расширяет существующую bounded
process boundary, а не создаёт отдельную процессную архитектуру.

---

## 8. Контракт анализатора

### 8.1. Требования к анализатору

Каждый анализатор обязан иметь:

- стабильный `analyzer_id`;
- `analyzer_version`;
- поддерживаемый тип медиа;
- объявленные условия применимости;
- типизированные настройки;
- ограничение времени;
- детерминированную обработку ошибок;
- метод формирования структурированного результата;
- тесты контракта.

Анализатор не должен:

- получать `TaskRegistry` или изменять task status/stage;
- управлять cleanup;
- самостоятельно формировать итоговый риск;
- записывать итоговый JSON напрямую;
- вызывать `ResultRepository`;
- управлять HTTP-ответом;
- хранить исходный файл долговременно;
- формировать нормализованные `Finding` вместо `FindingFormationService`.

Runtime использует закрытый каталог встроенных анализаторов, определённый в
`PROJECT.md` §6.10: CORE и явно разрешённый дипломный experimental tier.
Рабочий процесс разрешает ключи этого каталога и единственную явно разрешённую
worker-only запись прототипа VRC2 из `PROJECT.md` §6.10;
регистрация, типизированные настройки, требования предобработки и проверка
результатов согласуются с его метаданными. Fake-анализаторы из `tests/support`
не входят в production-каталог или wheel. Частный тестовый resolver требует
явного внедрения в тестовую сборку; конфигурация его не включает.

Worker-only прототип использует существующие `AnalyzerRequest` и `AnalyzerResult`,
private transport, проверки размера/идентичности и timeout/reap. Его ID
`video_repeated_content_correspondence_v2_prototype` не разрешается runtime
resolver и отсутствует в runtime registrations. Результат — измерительный:
`score=null`, `score_name=null`, пустой `candidate_findings`; диагностические
insufficiency states находятся в `raw_metrics`, не расширяют enum статусов
или public/config schema. Missing/corrupt dense evidence сохраняет существующую
техническую ошибку, неподходящий media/geometry — неприменимость.

Внутренняя `_WorkerAnalyzerDefinition.maturity` различает `CORE`, `EXPERIMENTAL`
и `EXPERIMENTAL_WEAK`. `_built_in_analyzer_registrations()` и CORE resolver
сохраняют исторические пять методов; `_runtime_analyzer_registrations()` и
runtime resolver включают также закрытый experimental набор. Maturity не
добавляется в `AnalyzerRegistration`, worker transport, `AnalyzerResult`, JSON
или YAML schema. В Sprint 1 experimental результаты содержат только
`raw_metrics`, `score=null`, `score_name=null`, пустой `candidate_findings`;
проверка формирования Findings использует runtime-каталог и отклоняет попытку
выдать кандидат от такого метода. Недостаток измерительной поддержки отражается
в метриках завершённого результата, неприменимый профиль — `not_applicable`,
повреждение необходимого артефакта — существующая техническая ошибка.
`result.include_raw_metrics` управляет сохранением метрик как прежде;
дипломный профиль включает его явно. WebUI показывает ID, статус, summary и
сохранённые измерения анализаторов, в том числе результатов без Findings.

### 8.2. Логический интерфейс

Пример описывает существующий внутренний логический контракт `Analyzer`
из `src/fakedetector/analyzers/_models.py`, а не новый публичный API.
Уточнение отражает уже реализованный Protocol и не меняет требования к
анализаторам, публичные схемы, семантику регистрации или закрытый каталог.

```python
from typing import ClassVar, Protocol


class Analyzer(Protocol):
    analyzer_id: ClassVar[str]
    analyzer_name: ClassVar[str]
    analyzer_version: ClassVar[str]
    group: ClassVar[str]
    supported_media_types: ClassVar[frozenset[MediaType]]

    def check_applicability(
        self,
        request: AnalyzerRequest,
    ) -> ApplicabilityResult: ...

    def analyze(
        self,
        request: AnalyzerRequest,
    ) -> AnalyzerResult: ...
```

Синхронность интерфейса является логической. Общий адаптер анализаторов выполняет
каждый analyzer invocation в отдельном spawned child process; matrix
`execution_mode` не вводится.

`ApplicabilityResult` минимально различает `applicable=true` и
`applicable=false` с безопасной причиной. При `false` метод `analyze()` не
вызывается.

### 8.3. `AnalyzerRequest`

Содержит:

- `analysis_id`;
- тип медиа;
- проверенный дескриптор файла;
- подготовленные данные;
- безопасный снимок настроек анализатора;
- лимит времени;
- сведения о качестве входа, необходимые методу.

Не содержит API-токенов, пользовательских паролей и несвязанных данных источника.
Physical workspace/source paths также не являются обычными полями
`AnalyzerRequest`.

### 8.4. `AnalyzerResult`

```json
{
  "analyzer_id": "audio_video_sync_analyzer",
  "analyzer_version": "1.0.0",
  "media_type": "video",
  "group": "multimodal",
  "status": "completed",
  "applicable": true,
  "started_at": "2026-07-24T14:35:25Z",
  "finished_at": "2026-07-24T14:35:42Z",
  "duration_ms": 17000,
  "score": 0.94,
  "score_name": "model_confidence",
  "summary": "Выявлено устойчивое несоответствие аудио и движения губ.",
  "raw_metrics": {},
  "candidate_findings": [],
  "warnings": [],
  "errors": []
}
```

Обязательные поля:

| Поле | Тип |
|---|---|
| `analyzer_id` | string |
| `analyzer_version` | string |
| `media_type` | `MediaType` |
| `group` | string |
| `status` | `AnalyzerStatus` |
| `applicable` | boolean |
| `started_at` | datetime|null |
| `finished_at` | datetime|null |
| `duration_ms` | integer|null |
| `score` | number|null |
| `score_name` | string|null |
| `summary` | string |
| `raw_metrics` | object |
| `candidate_findings` | array |
| `warnings` | array |
| `errors` | array of `ErrorDetail` |

Правила:

- `score` имеет смысл только вместе с `score_name`;
- `score` отдельного анализатора не является итоговой вероятностью подделки;
- при `status=not_applicable` поле `applicable=false`;
- при `error` и `timeout` ошибка обязательна;
- при `skipped` должна быть указана безопасная причина.

Registered, но disabled analyzer не входит в active plan: applicability и
`analyze()` не вызываются, `AnalyzerResult` не создаётся. Enabled analyzer,
пропущенный runtime policy, получает `skipped`; enabled, но неприменимый —
`not_applicable`. Результаты детерминированно упорядочены по ID из per-media
`enabled` config, и внутри task analyzers выполняются sequentially, не более
одного generic worker одновременно.

При `error_handling.continue_if_analyzer_fails=false` первый `ERROR` или `TIMEOUT`
сохраняется, а для каждого оставшегося элемента активного плана создаётся `SKIPPED`.
Каждый такой результат проходит тот же callback публикации в порядке конфигурации;
требования предобработки не пересчитываются, применимость и выполнение анализатора
не вызываются. Ранее полученный `NOT_APPLICABLE` сохраняется. `SKIPPED` использует
идентификатор, версию и группу регистрации, фактический тип медиа, `applicable=true`
без утверждения о выполненной проверке применимости; `started_at`, `finished_at`,
`duration_ms`, `score` и `score_name` равны `null`, метрики, признаки, предупреждения
и ошибки пусты. Статическое безопасное `summary` сообщает о пропуске политикой после
предыдущего сбоя. Результат проверяется тем же сериализатором и пределом §8.5.

До task execution registry/config validation обнаруживает unknown или duplicate
enabled analyzer ID, media mismatch и invalid analyzer settings. Raw
`analyzers.settings` проходит analyzer-owned typed validation. Future
analyzer-specific settings не добавляются целиком в global `AppConfig` schema.

### 8.5. Worker timeout и private transport

Parent internal models преобразуются в private picklable `WorkerRequest`, который
передаётся trusted spawned worker; opaque parent capabilities напрямую не
pickle-ятся. Worker-local read-only inputs затем формируют `AnalyzerRequest`.
Private request может содержать controlled internal filesystem locations
подготовленных artifacts, но они не являются reusable public API, не попадают в
public prepared fields, `AnalysisResult`, `AnalyzerResult` или safe logs/errors.
Media bytes через IPC не передаются.

Полный `ValidatedFileDescriptor` через транспорт рабочего процесса не передаётся. Ограниченная
внутренняя проекция `_AnalyzerFileFacts` содержит только машинные факты: тип медиа, сведения о
расширении и MIME, размер, SHA-256, результаты валидации и соответствующие технические
параметры. Поле `original_name`, предназначенное только для отображения, идентификаторы
пользовательского интерфейса и возможности родительского процесса в проекции отсутствуют;
контролируемые локальные пути рабочего процесса остаются отдельными внутренними деталями
транспорта. Размер JSON-проекции ограничен 16 384 байт независимо от семантики
`original_name` в публичной доменной модели.

Размер конверта ответа ограничен 65 536 байт. Для `kind=result` фактический компактный
конверт занимает 27 байт, поэтому внутренний предел канонического `AnalyzerResult` при
выполнении анализатора равен `_MAX_ANALYZER_RESULT_BYTES = 65_509` байт UTF-8. Он
вычисляется из реального конверта, проверяется после нормализации, выполняемой каркасом,
до ответа рабочего процесса и повторно до авторитетной публикации. Результат точно на границе
помещается без повторной JSON-сериализации; превышение становится контролируемой ошибкой
контракта или выполнения анализатора. Это не глобальное ограничение публичного или доменного
`AnalyzerResult` и не запрещает `score`, вложенные `raw_metrics` или `candidate_findings`.

Закрытая для записи оболочка потока внутри рабочего процесса анализатора
одинаково классифицирует для исходного файла и артефактов ошибки базового потока
при `open()`, `read()`, `seek()`, `tell()`, итерации и `close()` как
`WORKER_ERROR` с последующей фатальной `AnalyzerInfrastructureError`. `OSError`,
созданный логикой анализатора, остаётся `ANALYZER_ERROR` и каноническим
`AnalyzerStatus.ERROR`; исходные сведения ОС, трассировка стека и физический путь
наружу не передаются.

Нормальный `AnalyzerResult.status=timeout` допускается только после deadline,
terminate, bounded join, при необходимости kill и подтверждённого join/reap.
Если после escalation stop/reap подтвердить невозможно, это fatal
infrastructure/orchestration failure, а не analyzer timeout; ordinary cleanup не
выполняется так, будто активного reader гарантированно нет. Требование отсутствия
abandoned worker относится к supported normal timeout paths и не обещает
абсолютной гарантии против отказа ОС.

### 8.6. Overall processing budget и continue policy

`limits.processing_timeout_seconds` — общий monotonic budget выполнения анализа.
Deadline фиксируется на входе `AnalysisExecutionService.execute(task)` сразу после
Stage 4 execution claim при `RUNNING / PREPROCESSING`. Каждая bounded operation
использует `min(operation/analyzer timeout, remaining overall budget)`; wall
datetime не используется как duration source. Новый monotonic claim timestamp
или другое поле Stage 4 aggregate только ради этого budget не вводится.

Analyzer-specific timeout при доступном overall budget создаёт factual
`AnalyzerResult` со `status=AnalyzerStatus.TIMEOUT`, после чего последовательное
выполнение продолжается по continue policy. Исчерпание общего budget является
task-level processing failure; оставшиеся enabled analyzers после начала
`ANALYSIS` могут получить `SKIPPED`. Исчерпание общего budget до публикации
`Stage7TaskData` возвращает `FAILED` без публикации оценки полноты и риска;
успешная публикация остаётся границей фиксации из §3.1.

В schema `1.0` runtime policy принадлежит
`error_handling.continue_if_analyzer_fails`. Существующий
`analyzers.defaults.continue_on_error` — legacy duplicate; пока оба поля есть,
они обязаны совпадать, иначе startup завершается `invalid_configuration`.
Отдельные global/default semantics не вводятся. Удаление или deprecation требует
будущей schema revision. `error_handling.mark_partial_on_analyzer_failure` не управляет продолжением
анализаторов: полнота, `partial` и основной исход определяются оценкой анализа.

### 8.7. Safe external-process boundary

Reusable bounded subprocess primitive отвечает только за process safety:
argument list, `shell=False`, disabled stdin, controlled cwd, bounded stdout,
bounded/discarded stderr, timeout и terminate/kill/reap с safe factual outcome.
Первичная проверка и предобработка используют отдельные semantic adapters поверх primitive;
существующие Stage 3 media rejection и infrastructure semantics не меняются.

FFmpeg/ffprobe получают media input только как абсолютный канонический
application-owned путь к `source` или зарегистрированному artifact. Значение
`original_name` не участвует в argv и не может стать option или protocol input.
Непосредственно перед каждым media input задаётся
`-protocol_whitelist file`; intentional controlled output `pipe:1` не является
пользовательским input. Executable name и все остальные аргументы задаёт
trusted application code. Это запрещает user-controlled network/protocol input,
но не является OS process sandbox, CPU/RAM quota или защитой от hostile process
под той же account.

Внутренний режим передачи stdout напрямую в приёмник сохраняет ту же процессную границу:
stdout читается ограниченными блоками и потоково передаётся механизму записи без накопления
полного медиавывода в Python. Приёмник не принимает байты сверх остатка бюджета созданных
артефактов. При тайм-ауте, превышении ограничения вывода или ошибке записи в приёмник сначала
выполняется ограниченная по времени последовательность `terminate`/`kill`/`reap`; невозможность подтвердить
`reap` имеет приоритет и передаёт существующий барьер безопасности очистки вместо обычного исхода
`resource_limit` или тайм-аута.

---

## 9. Контракт признака `Finding`

### 9.1. Модель

```json
{
  "finding_id": "finding_bda1b8994b8d3b65ffc5bdd2c8b1c155aabe0c4865007acfdd0aba11d271506d",
  "group": "multimodal",
  "type": "audio_video_desynchronization",
  "severity": "critical",
  "source_analyzer_id": "audio_video_sync_analyzer",
  "source_analyzer_version": "1.0.0",
  "description": "Выявлено устойчивое несоответствие аудиодорожки и движения губ.",
  "localization": {
    "type": "time_interval",
    "start_seconds": 12.1,
    "end_seconds": 19.5
  },
  "source_score": 0.94,
  "score_impact": null,
  "critical_override_eligible": false,
  "correlation_group": "face_sync_segment_1",
  "evidence_refs": []
}
```

### 9.2. Поля

| Поле | Тип | Обязательность |
|---|---|---:|
| `finding_id` | string | да |
| `group` | string | да |
| `type` | string | да |
| `severity` | `FindingSeverity` | да |
| `source_analyzer_id` | string | да |
| `source_analyzer_version` | string | да |
| `description` | string | да |
| `localization` | `Localization|null` | да |
| `source_score` | number|null | да |
| `score_impact` | number|null | да |
| `critical_override_eligible` | boolean | да |
| `correlation_group` | string|null | да |
| `evidence_refs` | array of string | да |

`critical_override_eligible=true` разрешается только утверждённой политикой. Высокий `source_score` сам по себе не делает признак критическим.

### 9.3. Локализация `Localization`

Допустимые варианты:

#### Файл целиком

```json
{ "type": "file" }
```

#### Область изображения

```json
{
  "type": "bounding_box",
  "x": 0.21,
  "y": 0.15,
  "width": 0.34,
  "height": 0.42,
  "coordinate_space": "normalized"
}
```

Координаты нормализованы в диапазоне `0..1`.

#### Временной интервал

```json
{
  "type": "time_interval",
  "start_seconds": 12.1,
  "end_seconds": 19.5
}
```

#### Интервал кадров

```json
{
  "type": "frame_interval",
  "start_frame": 302,
  "end_frame": 487
}
```

Дополнительные виды локализации требуют повышения минорной версии схемы.

### 9.4. Политика формирования признаков MVP v1

`FindingFormationService` преобразует analyzer `candidate_findings` в нормализованные `Finding`.
Для первоначального профиля v1 действуют следующие нормативные ограничения:

- все первоначальные findings имеют `severity=weak`;
- `AnalyzerResult.score=null` и `AnalyzerResult.score_name=null`;
- `Finding.source_score=null` и `Finding.score_impact=null`;
- `Finding.critical_override_eligible=false`;
- AI probability не формируется;
- heuristic thresholds не получают статистической интерпретации и являются
  versioned deterministic MVP defaults.

Analyzer identity, analyzer version и связь finding с источником сохраняются при
преобразовании. Значения threshold могут изменяться только после
обоснования deterministic positive/negative/challenge fixtures и фиксации
изменения. Это уточнение поведения не меняет структуру external schema `1.0`.

### 9.5. Детерминированный `finding_id` v1

`FindingFormationService` формирует content-addressed идентификатор нормализованного наблюдаемого
факта:

```text
finding_id = "finding_" + SHA-256(canonical identity projection).hexdigest()
```

Используется полный lowercase hexadecimal SHA-256 digest. Identity projection
содержит только:

- `source_analyzer_id`;
- `source_analyzer_version`;
- `group`;
- `type`;
- `localization`;
- `correlation_group`;
- `duplicate_ordinal`.

В identity projection не входят `description`, `severity`, `source_score`,
`score_impact`, `critical_override_eligible`, `evidence_refs` и `analysis_id`.
Канонические байты вычисляются точно следующим способом:

```python
json.dumps(
    identity_projection,
    sort_keys=True,
    separators=(",", ":"),
    ensure_ascii=False,
    allow_nan=False,
).encode("utf-8")
```

До назначения `duplicate_ordinal` candidates нормализуются и повторно
валидируются, затем группируются по одинаковой базовой identity projection без
ordinal. Внутри группы они сортируются по полному каноническому private candidate
representation; ordinal является целым числом от `1` до `N`. Обычно он равен
`1`. Полностью идентичные candidates могут различаться ordinal, поскольку их
взаимный порядок не несёт дополнительной семантики.

Идентификатор не зависит от порядка завершения analyzer workers и от вставки
несвязанного finding. Уникальность гарантируется в пределах одного analysis
result. Будущая persistence может использовать composite key
`(analysis_id, finding_id)`; `analysis_id` в hash не включается.

---

## 10. Контракт полноты анализа

### 10.1. `AnalysisCompleteness`

```json
{
  "status": "partial",
  "planned_analyzers": 4,
  "applicable_analyzers": 4,
  "completed_analyzers": 3,
  "failed_analyzers": 1,
  "timed_out_analyzers": 0,
  "skipped_analyzers": 0,
  "not_applicable_analyzers": 0,
  "coverage_ratio": 0.75,
  "missing_capabilities": ["synthetic_speech_analyzer"],
  "explanation": "Выполнено 3/4 применимых анализаторов при planned=4; coverage_ratio=0.75; error=[synthetic_speech_analyzer]; timeout=[]; skipped=[]; not_applicable=[]. Статус partial: покрытие достаточно для ограниченной оценки, но анализ неполон."
}
```

### 10.2. Правила

Алгоритм полноты v1 использует `minimum_for_assessment=0.5` и точный активный
рабочий план для типа медиа:

- `planned_analyzers` — число идентификаторов анализаторов активного плана;
- `completed_analyzers` — число результатов `completed`;
- `failed_analyzers` — число результатов `error`;
- `timed_out_analyzers` — число результатов `timeout`;
- `skipped_analyzers` — число результатов `skipped`;
- `not_applicable_analyzers` — число результатов `not_applicable`;
- `applicable_analyzers = planned_analyzers - not_applicable_analyzers`;
- одновременно `applicable_analyzers = completed + error + timeout + skipped`;
- при `applicable_analyzers > 0` значение `coverage_ratio` равно
  `completed_analyzers / applicable_analyzers`, иначе равно `0.0`;
- искусственное округление `coverage_ratio` запрещено.

Статус `insufficient` применяется, если выполняется хотя бы одно условие:

- `planned_analyzers == 0`;
- `applicable_analyzers == 0`;
- `completed_analyzers == 0`;
- `coverage_ratio < minimum_for_assessment`.

Статус `complete` применяется, если `completed_analyzers > 0`, все применимые
анализаторы завершены и отсутствуют `error`, `timeout` и `skipped`. Во всех
остальных случаях с `completed_analyzers > 0` и
`coverage_ratio >= minimum_for_assessment` применяется `partial`. Равенство
порогу `0.5` даёт `partial`, если условия `complete` не выполнены.

При `insufficient` поля `RiskAssessment.score`, `score_based_level` и
`final_level` равны `null`. Для `complete`, `partial` и `insufficient` все семь
счётчиков и `coverage_ratio` обязательны и сохраняют перечисленные выше
инварианты.

`not_assessed` не является результатом рабочей оценки Stage 7 для принятой задачи
и используется только для терминального `rejected` либо `failed`, когда Stage 7 не
сформировал авторитетную оценку. В этом состоянии
`planned_analyzers`, `applicable_analyzers`, `completed_analyzers`,
`failed_analyzers`, `timed_out_analyzers`, `skipped_analyzers`,
`not_applicable_analyzers` и `coverage_ratio` равны `null`, а
`missing_capabilities=[]`. Нули как подстановочные значения неизвестных фактов
запрещены.

### 10.3. `missing_capabilities`

Для MVP ключ возможности равен `analyzer_id`. В список включаются идентификаторы
анализаторов активного плана со статусами `error`, `timeout`, `skipped` и
`not_applicable`. Порядок совпадает с порядком активного плана; дубликаты
запрещены.

Список описывает пробелы относительно текущего активного профиля и не является
исчерпывающим перечнем всех теоретически возможных возможностей экспертного
анализа.

### 10.4. Версионирование

Алгоритм полноты v1 входит в единый пакет правил Stage 7
`score_model_v1@0.1.0`. Новое публичное поле `algorithm_version` не добавляется.
Существующий `config_snapshot_id` продолжает идентифицировать точную
конфигурацию конкретного выполнения.

**Статус политики полноты v1: FIXED.**

---

## 11. Контракт риск-оценки

### 11.1. `RiskAssessment`

```json
{
  "model_id": "score_model_v1",
  "model_version": "0.1.0",
  "score": 25,
  "score_based_level": "medium",
  "critical_override_applied": false,
  "critical_finding_ids": [],
  "final_level": "medium",
  "probability": null,
  "probability_method": null,
  "summary": "Выявлены технические признаки, требующие дополнительной проверки.",
  "explanation": "Полнота: status=partial. Finding finding_0001: type=test_signal, severity=significant, source=test_analyzer@1.0.0. Scoring bucket: representative=finding_0001, contribution=25, подавленные повторные вклады=[]. Score=25; thresholds: low=0..5, medium=6..29, high>=30. Critical override: applied=false.",
  "limitations": [
    "Модель score является внутренней детерминированной эвристикой проекта, а не статистической моделью.",
    "Поле probability не рассчитывается и остаётся null.",
    "Оценка покрывает только текущий активный профиль анализаторов."
  ]
}
```

### 11.2. Поля

| Поле | Тип | Правило |
|---|---|---|
| `model_id` | string | Идентификатор алгоритма агрегации |
| `model_version` | string | Версия правил и весов |
| `score` | number|null | Только если активна балльная модель |
| `score_based_level` | `RiskLevel|null` | Уровень до critical override |
| `critical_override_applied` | boolean | Факт применения правила |
| `critical_finding_ids` | array | Основания override |
| `final_level` | `RiskLevel|null` | Итоговый уровень |
| `probability` | number|null | Только при валидированном методе |
| `probability_method` | string|null | Обязателен вместе с probability |
| `summary` | string | Краткое резюме |
| `explanation` | string | Объяснение результата |
| `limitations` | array of string | Ограничения оценки |

### 11.3. Обязательные ограничения

Баллы и пороги в этом подразделе относятся к историческому `score_model_v1`;
отдельная дипломная политика использует тот же контракт по §11.7.

- `model_id=score_model_v1`, `model_version=0.1.0` для набора правил v1;
- вклады по `severity`: `weak=5`, `significant=25`, `critical=25` до
  `critical_override`;
- `0..5 → low`, `6..29 → medium`, `30 и выше → high`;
- `score` рассчитывается только при полноте `complete` или `partial`;
- при полноте `insufficient` поля `score`, `score_based_level` и `final_level`
  равны `null`;
- `probability=null` и `probability_method=null` во всех результатах Stage 7 v1;
- запрещено копировать максимальный `AnalyzerResult.score` в `probability`;
- `source_score` и `confidence` не участвуют в `score` v1;
- каждый `Finding` до подсчёта баллов должен иметь ровно один связанный
  `AnalyzerResult` с совпадающими `analyzer_id`/`source_analyzer_id`,
  `analyzer_version`/`source_analyzer_version` и `group`, а также со
  `status=completed` и `applicable=true`; противоречие отклоняется как
  `invalid_risk_input`;
- при `critical_override_applied=true` массив `critical_finding_ids` не пуст;
- модель `score` является детерминированной эвристикой проекта, а не
  статистической моделью или `probability`.

### 11.4. Политика корреляции v1

`Finding` с `correlation_group=null` создаёт отдельную группу подсчёта баллов.
Одинаковые непустые значения `correlation_group` объединяют объекты `Finding` в
одну такую группу. Её вклад равен максимальному вкладу по `severity`. При
равенстве представителем становится `Finding` с минимальным `finding_id`.

Остальные `Finding` сохраняются в результате и `explanation`, но повторно
`score` не увеличивают. `Finding.score_impact` остаётся `null`: полный вклад
группы не назначается одной из равноправных локализаций.

### 11.5. `critical_override` v1

Рабочее значение по умолчанию — `enabled=false`. Доверенный каталог
critical-правил текущего Profile B пуст. Ни один текущий `Finding` Stage 6 не
повышается до `critical` и не получает `critical_override_eligible=true`.

Общий механизм `critical_override` применяется только при одновременном
выполнении условий:

- полнота равна `complete` или `partial`;
- конфигурация задаёт `critical_override.enabled=true`;
- `Finding.type` входит в настроенный список разрешённых типов;
- доверенное точное правило содержит тот же `Finding.type`, `source_analyzer_id` и
  `source_analyzer_version`;
- `Finding` имеет `severity=critical` и `critical_override_eligible=true`;
- связанный `AnalyzerResult` имеет `status=completed`, `applicable=true` и точно
  совпадающие идентификатор и версию анализатора;
- `Finding` присутствует в авторитетном входе Stage 7.

Идентификаторы `finding_id`, удовлетворившие условиям, хранятся
детерминированно. При срабатывании значения `critical_override_applied=true` и
`final_level=high`. При `insufficient` механизм не применяется. Общий механизм
разрешено проверять только тестовым доверенным правилом; фиктивная рабочая
возможность не добавляется.

### 11.6. `explanation` и `limitations`

Для `score_model_v1` поле `explanation` детерминированно перечисляет `finding_id`, `Finding.type`,
`severity`, исходный анализатор и его версию, группы подсчёта баллов,
`correlation_group`, представителя, подавленные повторные вклады, `score`,
`thresholds`, факт `critical_override` и статус полноты.

`limitations` формируется в стабильном порядке и отражает:

1. модель `score` как внутреннюю детерминированную эвристику проекта, а не
   статистическую модель;
2. отсутствие расчёта `probability`;
3. охват только активного профиля;
4. `missing_capabilities`, если они есть;
5. анализаторы со статусами `error`/`timeout`/`skipped`, если они есть;
6. неполноту и `not_applicable`, если они есть;
7. при пустом `Finding[]` — отсутствие найденных признаков доступными методами,
   которое не является доказательством подлинности.

Формулировки не должны утверждать подделку, подлинность или экспертный вывод
сильнее фактических наблюдений.

**Статус политик риска, корреляции и `critical_override` v1: FIXED.**

### 11.7. `diploma_ensemble_v1` в существующей схеме

`model_id=diploma_ensemble_v1`, `model_version=0.1.0` обозначают дипломный
эвристический ансамбль. `RiskAssessment.score` содержит конечное число `0..100`
при `complete`/`partial`; при `insufficient` score, score_based_level и final_level
равны null. `probability` и `probability_method` всегда null,
`critical_override_applied=false`, `critical_finding_ids=[]`.
Алгоритм полноты и матрица рекомендаций остаются прежними. Формулы и смысл шкалы
принадлежат [PROJECT §10.8](PROJECT.md#diploma-ensemble),
точные нормализаторы — [METHODS](METHODS.md#diploma-ensemble-normalization).

Новых публичных полей, API routes или версии схемы `AnalysisResult` нет.
Девять experimental анализаторов сохраняют собственный `score=null`, пустые
candidate_findings и отсутствие нормализованных Findings. Их raw_metrics
используются до существующей проекции `include_raw_metrics`; скрытие измерений
при сохранении не меняет уже рассчитанную оценку. CORE provenance проверяется
до выбора политики. Неизвестный analyzer ID, несовместимый media type/версия,
неверный measurement profile, повреждённые используемые структуры, bool/string
вместо числа, выход за домен сверх численного допуска METHODS и nonfinite
отклоняются как `invalid_risk_input`.
Это не нулевой сигнал и не частично принятая оценка.

Единственное отдельное исключение для Stage 13 — точный
`audio_aasist_l_measurement@1.0.0`, AUDIO, group `audio`, с null score/score_name
и пустыми candidate_findings/нормализованными Findings. Его AnalyzerResult
проходит в отчёт, выполнение входит в полноту активного плана; raw logits не
используются ни одним нормализатором. Публичная схема не меняется, остальные
unknown IDs отклоняются. Точная non-scoring граница — PROJECT §10.8.

`summary` кратко показывает эвристический сигнал и уровень. `explanation`
детерминированно содержит model identity, media type, score, пороги, полноту,
формулу с канонической ёмкостью типа медиа, четыре семейства, отклики/веса
анализаторов и уменьшенные вклады. Ёмкость выводится из политики PROJECT,
не из доступных откликов. Наибольшие положительные отклики сортируются по убыванию
вклада, затем по ключу семейства.
`limitations` раскрывает ограничения эвристики и недоступные свидетельства:
`not_planned`, `not_applicable`, `error`, `timeout`, `skipped`,
`insufficient_evidence`. `completed_no_signal` означает только нулевой отклик
доступной проверки. При пустом плане media type нельзя вывести из результатов;
объяснение явно сообщает это, оценка и ёмкость отсутствуют. При непустом плане
тип медиа выводится из согласованных результатов; расширения входа lifecycle не требуется.

---

## 12. Контракт рекомендации

### 12.1. `Recommendation`

```json
{
  "primary_action": "manual_review",
  "additional_actions": [
    "verify_source_via_independent_channel"
  ],
  "text": "Рекомендуется выполнить ручную проверку и подтвердить источник по независимому каналу.",
  "requires_manual_review": true
}
```

### 12.2. Действия

```text
no_additional_action
manual_review
verify_source
verify_source_via_independent_channel
request_better_quality_source
retry_analysis
escalate_to_security
send_to_incident_response
```

Автоматическое удаление письма, блокировка пользователя и автоматическое подтверждение бизнес-операции не входят в контракт ядра MVP.

### 12.3. Политика `Recommendation` v1

| Полнота | Риск | `primary_action` | `additional_actions` | `requires_manual_review` |
|---|---|---|---|---:|
| `complete` | `low` | `no_additional_action` | `[]` | `false` |
| `complete` | `medium` | `manual_review` | `[verify_source_via_independent_channel]` | `true` |
| `complete` | `high` | `escalate_to_security` | `[manual_review, verify_source_via_independent_channel, send_to_incident_response]` | `true` |
| `partial` | `low` | `manual_review` | `[retry_analysis]` | `true` |
| `partial` | `medium` | `manual_review` | `[verify_source_via_independent_channel, retry_analysis]` | `true` |
| `partial` | `high` | `escalate_to_security` | `[manual_review, verify_source_via_independent_channel, retry_analysis]` | `true` |
| `insufficient` | `null` | `manual_review` | `[retry_analysis]` | `true` |

`not_assessed` не образует рабочую ветвь Stage 7 для принятой задачи.
Человекочитаемый `text` формируется детерминированными русскими шаблонами, не
утверждает подлинность или подделку и не запускает перечисленные действия
автоматически.

Для `complete + low` текст уточняет границу `no_additional_action`: система
не рекомендует дополнительных действий по выполненным проверкам; низкий
технический риск относится только к проверенным признакам и не подтверждает
подлинность или безопасность файла. Матрица действий и обязательность ручной
проверки от этого пояснения не меняются.

**Статус политики `Recommendation` v1: FIXED.**

---

## 13. Ошибки и предупреждения

### 13.1. `ErrorDetail`

```json
{
  "code": "file_signature_mismatch",
  "category": "validation",
  "message": "Фактический тип файла не соответствует заявленному.",
  "retryable": false,
  "field": "file",
  "analyzer_id": null,
  "safe_details": {}
}
```

Поля:

- `code` — стабильный машинный код;
- `category` — категория;
- `message` — безопасное человекочитаемое сообщение;
- `retryable` — можно ли повторить операцию без изменения входа;
- `field` — связанное поле, если применимо;
- `analyzer_id` — источник ошибки анализатора;
- `safe_details` — только безопасные структурированные детали.

### 13.2. Категории

```text
authentication
authorization
validation
unsupported_media
resource_limit
processing
analyzer
storage
cleanup
configuration
internal
```

### 13.3. Канонические коды MVP

| Код | Категория | Смысл |
|---|---|---|
| `authentication_required` | authentication | Не предоставлен токен/сессия |
| `authentication_failed` | authentication | Недействительные данные доступа |
| `invalid_multipart` | validation | Multipart body или его структура не прошли безопасный разбор |
| `file_missing` | validation | Файл не передан |
| `file_empty` | validation | Пустой файл |
| `file_too_large` | resource_limit | Превышен лимит |
| `missing_extension` | unsupported_media | В `original_name` отсутствует обязательное расширение |
| `unsupported_extension` | unsupported_media | Расширение не поддерживается |
| `unsupported_mime_type` | unsupported_media | MIME не поддерживается |
| `file_signature_mismatch` | validation | Несоответствие сигнатуры |
| `unsafe_or_unreadable_file` | validation | Файл не удалось безопасно прочитать |
| `unsupported_media_type` | unsupported_media | Тип не image/audio/video |
| `stage5_resource_limit` | resource_limit | Превышен предел количества или размера созданных артефактов |
| `processing_timeout` | processing | Общий тайм-аут задачи |
| `analyzer_error` | analyzer | Ошибка конкретного анализатора |
| `analyzer_timeout` | analyzer | Тайм-аут анализатора |
| `result_not_found` | storage | Результат не найден |
| `result_write_failed` | storage | Не удалось атомарно сохранить результат |
| `cleanup_failed` | cleanup | Не удалось очистить данные |
| `invalid_configuration` | configuration | Конфигурация не прошла проверку |
| `internal_error` | internal | Непредвиденная системная ошибка |

Новые коды добавляются без переиспользования смысла существующих.

---

## 14. Контракт итогового результата `AnalysisResult`

### 14.1. Верхнеуровневая структура

```json
{
  "schema_version": "1.0",
  "analysis_id": "01J3...",
  "created_at": "2026-07-24T14:35:22Z",
  "updated_at": "2026-07-24T14:36:18Z",
  "status": "partial",
  "stage": "finished",
  "source": {},
  "file": {},
  "processing": {},
  "analyzers": [],
  "findings": [],
  "completeness": {},
  "risk_assessment": {},
  "recommendation": {},
  "cleanup": {},
  "warnings": [],
  "errors": []
}
```

`AnalysisResult` схемы `1.0` существует только как терминальный результат:
допустимы статусы `completed`, `partial`, `rejected`, `failed` и только
`stage=finished`. `queued`, `running` и любой иной этап обработки запрещены.
Поля `file`, `risk_assessment`, `recommendation` и `cleanup` допускают `null`,
когда соответствующий факт не был достигнут. Это исправление схемы `1.0` до
появления первого рабочего потребителя API/WebUI; версия не повышается, чтение и
миграция `1.0 → 2.0` не вводятся.

### 14.2. Блок `processing`

```json
{
  "queued_at": "2026-07-24T14:35:22Z",
  "started_at": "2026-07-24T14:35:23Z",
  "finished_at": "2026-07-24T14:36:18Z",
  "duration_ms": 55000,
  "config_snapshot_id": "config_sha256_prefix",
  "application_version": "0.1.0"
}
```

`queued_at` и `started_at` допускают `null`, если задача фактически не была
поставлена в очередь или запущена. Для терминального результата `finished_at`
обязателен, а `updated_at == processing.finished_at`. Временная метка не выводится
из другого события и не создаётся как подстановочное значение.

`duration_ms` определяется только фактическим запуском:

- при `started_at=null` значение `duration_ms` равно `null`;
- при ненулевом `started_at` значение `duration_ms` обязательно и равно целому
  числу полных миллисекунд между `started_at` и `finished_at`, то есть
  `(finished_at - started_at) // timedelta(milliseconds=1)`;
- `queued_at` не участвует в расчёте;
- нулевая длительность допустима, а интервал менее миллисекунды даёт `0`.

`application_version` равен явно заданному `server.application_version`.
Если override не задан, config model использует версию
установленного package из distribution metadata. Это provenance обработки,
а не `schema_version` и не версия risk-model или анализатора.

### 14.3. Блок `cleanup`

```json
{
  "status": "completed",
  "original_file_deleted": true,
  "intermediate_files_deleted": true,
  "quarantine_used": false,
  "finished_at": "2026-07-24T14:36:18Z",
  "errors": []
}
```

Для принятой Stage 4 задачи `finished_at` означает терминальное событие после
очистки. Временная метка получается после завершения непосредственного процесса
очистки, повторных попыток и карантина, когда фактический результат очистки уже
находится в `FACT_READY`. Она включается в собранный кандидат результата до
`save()`, но становится доступной потребителю только как часть уже сохранённого
`AnalysisResult` после публикации `FINISHED`. Принятый терминальный результат без
очистки запрещён. Обязательные инварианты принятой задачи:

```text
task.finished_at == task.cleanup.finished_at
AnalysisResult.updated_at == AnalysisResult.processing.finished_at
AnalysisResult.processing.finished_at == AnalysisResult.cleanup.finished_at
```

Canonical chronology сохраняется:

```text
executed:     created_at <= queued_at <= started_at <= finished_at
never-started: created_at <= queued_at <= finished_at, started_at = null
```

Equality разрешена. Naive и non-zero-offset timestamps отклоняются до mutation.
Late janitor cleanup quarantined resource не меняет historical `finished_at` или
зафиксированный `CleanupResult`.

Для зарегистрированного `Stage3Terminal` временная метка финализации получается
из `AuthoritativeLifecycleClock` не раньше всех фактических временных меток
Stage 3.
`cleanup` может быть `null`, когда владение и очистка фактически не требовались;
если очистка присутствует, её `finished_at` не может быть позже
`processing.finished_at`.

Для любого терминального `AnalysisResult` действует однонаправленный инвариант
`file != null → cleanup != null`. Обратное требование не вводится: сочетания
`file=null, cleanup=null` и `file=null, cleanup!=null` допустимы. Сборщик Stage 3
не создаёт `CleanupResult`, если фактического результата очистки нет.

### 14.4. Правила терминальных результатов

#### `completed`

- файл принят;
- `file` является `ValidatedFileDescriptor`;
- `queued_at`, `started_at` и `finished_at` содержат фактические временные метки;
- анализ выполнен с требуемой полнотой;
- `completeness.status=complete`;
- `risk_assessment` и `recommendation` не равны `null`, а
  `risk_assessment.final_level` определён;
- `cleanup` не равен `null`;
- результат сохранён;
- статус очистки отражает фактическое состояние.

#### `partial`

- файл принят;
- `file` является `ValidatedFileDescriptor`;
- `queued_at`, `started_at` и `finished_at` содержат фактические временные метки;
- результат анализа ограничен сбоями или неполнотой;
- полнота равна `partial` с ненулевым `risk_assessment.final_level` либо
  `insufficient` с `risk_assessment.score=null`,
  `risk_assessment.score_based_level=null` и `risk_assessment.final_level=null`;
- ограниченность результата явно отражена на верхнем уровне итогового
  `AnalysisResult`: top-level `warnings` достаточно только если хотя бы один
  warning содержит непустой после `.strip()` текст; также достаточно непустого
  `errors`, непустого после `.strip()` `completeness.explanation` или хотя бы
  одного непустого после `.strip()` элемента `risk_assessment.limitations`;
- предупреждения и ошибки только внутри отдельных `AnalyzerResult` сами по себе
  не удовлетворяют этому правилу;
- `recommendation` и `cleanup` не равны `null`.

Комбинация `status=partial`, `completeness.status=insufficient` и
нулевые `risk_assessment.score`, `risk_assessment.score_based_level` и
`risk_assessment.final_level` являются утверждённым уточнением контракта до
публикации внешнего API для схемы `1.0`: принятый файл может дать фактический
результат анализаторов, которого недостаточно для риск-оценки. Это уточнение не
повышает внешнюю `schema_version`. Обычный ограниченный анализ с
`completeness.status=partial` и ненулевым риском остаётся допустимым. Семантика
`rejected` и `failed` не меняется.

#### `rejected`

- ожидаемое нарушение требований к входу обнаружено на validation либо принято
  фактическое нормативное решение маршрутизации после подтверждённого владения
  Stage 4;
- анализаторы не запускались;
- `analyzers=[]`;
- `findings=[]`;
- `completeness.status=not_assessed`;
- `risk_assessment=null`;
- `recommendation=null`;
- причина отклонения присутствует в `errors` стабильным машинным кодом;
- `file` равен фактическому `InputFileDescriptor` либо `null`, но не
  `ValidatedFileDescriptor`;
- `queued_at=null`, `started_at=null`;
- очистка временного входа до передачи владения выполняется, когда владение
  фактически возникло, и отражается существующим блоком `cleanup`; если владение
  и очистка не требовались, `cleanup=null`.

#### `failed`

- внутренняя системная ошибка FakeDetector, а не нормативное свойство входа, не
  позволила продолжить обработку;
- `errors` содержит безопасную причину сбоя;
- `completeness.status=not_assessed`;
- `risk_assessment=null`, `recommendation=null`;
- `file`, `queued_at`, `started_at` и `cleanup` отражают только фактически
  достигнутое состояние;
- уже опубликованные `AnalyzerResult` и `Finding` сохраняются, но не
  фабрикуются;
- очистка выполняется и фиксируется после подтверждения, что сохранённый процесс
  или читающий поток больше не препятствует безопасной физической очистке; до
  такого подтверждения задача правдиво остаётся в `FAILED / CLEANUP`.

Любой терминальный результат с ненулевым `queued_at` относится к принятой задаче:
`file` обязан быть `ValidatedFileDescriptor`, `cleanup` не равен `null`, а
`cleanup.finished_at == processing.finished_at`.

К `rejected` относятся, в частности, отсутствие или неподдерживаемость
расширения, неподдерживаемый фактический MIME/тип, несоответствие сигнатуры или
типов, пустой или слишком большой файл и повреждённый/безопасно недекодируемый
input. Невозможность создать workspace, внутренняя ошибка записи и неожиданный
системный exception относятся к `failed` и не маскируются как invalid input.
Отсутствие внутреннего Stage 4 route/executor binding для канонического
`MediaType.IMAGE`, `MediaType.AUDIO` или `MediaType.VIDEO` также является
internal/infrastructure receiver failure до handoff confirmation, а не
`unsupported_media_type` или Stage 4 `rejected`.

Cleanup не добавляется в `ValidationResult`: Stage 3 отражает фактическое удаление
в `Stage3Terminal.cleanup` согласно разделу 6.9. Последующий lifecycle переносит
эти фактические данные в `CleanupResult` terminal `AnalysisResult` только когда
может сформировать весь итоговый результат без placeholders. Если промежуточные
артефакты не создавались, `intermediate_files_deleted=true` означает, что после
cleanup промежуточных файлов не осталось; это не утверждение об их создании.

Для зарегистрированного `Stage3Terminal` единые `AnalysisResultAssembler` и
`ResultFinalizationService` предоставляют синхронную операцию финализации: при
успешном `save()` канонический терминальный результат доступен в репозитории. Её
вызов из внешней HTTP-границы относится к Macro 2. Ошибка сохранения возвращает
безопасную типизированную ошибку с фактическим `analysis_id`, не создаёт
фиктивный результат, URL результата, кеш или обещание последующего GET либо
восстановления. `PreRegistrationError` не создаёт `AnalysisResult`. Повторная
попытка и восстановление после неудачного сохранения Stage 3 не вводятся Stage 9
Macro 1 и требуют отдельного будущего решения.

Stage 4 не формирует промежуточную или фиктивную версию `AnalysisResult` и не
фабрикует результаты анализаторов, признаки, полноту, оценку риска или
рекомендацию. После `FACT_READY` `Stage4TaskProcessor` передаёт отделённые
авторитетные факты финализатору Stage 8, который использует то же преобразование
сборщика, применяет политику сохранения и сохраняет полный терминальный результат
до публикации `FINISHED`.

### 14.5. Полный пример

Полный пример является **EXAMPLE** в части конкретных анализаторов и `Finding`;
поля полноты, риска и рекомендаций соответствуют зафиксированной политике
Stage 7 v1.

```json
{
  "schema_version": "1.0",
  "analysis_id": "01J3EXAMPLE0001",
  "created_at": "2026-07-24T14:35:22Z",
  "updated_at": "2026-07-24T14:36:18Z",
  "status": "partial",
  "stage": "finished",
  "source": {
    "channel": "api",
    "connector": "mail_connector",
    "external_system": "corporate_mail_gateway",
    "external_reference": "mail-784512"
  },
  "file": {
    "original_name": "video_message.mp4",
    "extension": "mp4",
    "declared_mime_type": "video/mp4",
    "detected_mime_type": "video/mp4",
    "media_type": "video",
    "size_bytes": 48231520,
    "sha256": "b9f4c7a8e0f8b2c1a7d6e3f9120d6a8e2f3b6c1d44f8e8a91d6f9e41a5b2c773",
    "signature_match": true,
    "safe_read": true,
    "technical_parameters": {
      "container": "mp4",
      "duration_seconds": 42.6,
      "video_codec": "h264",
      "audio_codec": "aac",
      "width": 1280,
      "height": 720,
      "fps": 25.0,
      "has_audio": true
    }
  },
  "processing": {
    "queued_at": "2026-07-24T14:35:22Z",
    "started_at": "2026-07-24T14:35:23Z",
    "finished_at": "2026-07-24T14:36:18Z",
    "duration_ms": 55000,
    "config_snapshot_id": "config_example",
    "application_version": "0.1.0"
  },
  "analyzers": [
    {
      "analyzer_id": "audio_video_sync_analyzer",
      "analyzer_version": "1.0.0",
      "media_type": "video",
      "group": "multimodal",
      "status": "completed",
      "applicable": true,
      "started_at": "2026-07-24T14:35:25Z",
      "finished_at": "2026-07-24T14:35:42Z",
      "duration_ms": 17000,
      "score": 0.94,
      "score_name": "model_confidence",
      "summary": "Выявлена аудиовизуальная несогласованность.",
      "raw_metrics": {},
      "candidate_findings": [],
      "warnings": [],
      "errors": []
    },
    {
      "analyzer_id": "synthetic_speech_analyzer",
      "analyzer_version": "0.1.0",
      "media_type": "video",
      "group": "audio_ml",
      "status": "error",
      "applicable": true,
      "started_at": "2026-07-24T14:35:25Z",
      "finished_at": "2026-07-24T14:35:27Z",
      "duration_ms": 2000,
      "score": null,
      "score_name": null,
      "summary": "Анализатор завершился ошибкой.",
      "raw_metrics": {},
      "candidate_findings": [],
      "warnings": [],
      "errors": [
        {
          "code": "analyzer_error",
          "category": "analyzer",
          "message": "Аудиоанализатор не выполнил проверку.",
          "retryable": true,
          "field": null,
          "analyzer_id": "synthetic_speech_analyzer",
          "safe_details": {}
        }
      ]
    }
  ],
  "findings": [
    {
      "finding_id": "finding_bda1b8994b8d3b65ffc5bdd2c8b1c155aabe0c4865007acfdd0aba11d271506d",
      "group": "multimodal",
      "type": "audio_video_desynchronization",
      "severity": "significant",
      "source_analyzer_id": "audio_video_sync_analyzer",
      "source_analyzer_version": "1.0.0",
      "description": "Выявлено устойчивое несоответствие аудиодорожки и движения губ.",
      "localization": {
        "type": "time_interval",
        "start_seconds": 12.1,
        "end_seconds": 19.5
      },
      "source_score": 0.94,
      "score_impact": null,
      "critical_override_eligible": false,
      "correlation_group": "face_sync_segment_1",
      "evidence_refs": []
    }
  ],
  "completeness": {
    "status": "partial",
    "planned_analyzers": 2,
    "applicable_analyzers": 2,
    "completed_analyzers": 1,
    "failed_analyzers": 1,
    "timed_out_analyzers": 0,
    "skipped_analyzers": 0,
    "not_applicable_analyzers": 0,
    "coverage_ratio": 0.5,
    "missing_capabilities": ["synthetic_speech_analyzer"],
    "explanation": "Выполнено 1/2 применимых анализаторов при planned=2; coverage_ratio=0.5; error=[synthetic_speech_analyzer]; timeout=[]; skipped=[]; not_applicable=[]. Статус partial: покрытие достаточно для ограниченной оценки, но анализ неполон."
  },
  "risk_assessment": {
    "model_id": "score_model_v1",
    "model_version": "0.1.0",
    "score": 25,
    "score_based_level": "medium",
    "critical_override_applied": false,
    "critical_finding_ids": [],
    "final_level": "medium",
    "probability": null,
    "probability_method": null,
    "summary": "Выявлены технические признаки, требующие дополнительной проверки.",
    "explanation": "Полнота: status=partial. Finding finding_bda1b8994b8d3b65ffc5bdd2c8b1c155aabe0c4865007acfdd0aba11d271506d: type=audio_video_desynchronization, severity=significant, source=audio_video_sync_analyzer@1.0.0. Scoring bucket: representative=finding_bda1b8994b8d3b65ffc5bdd2c8b1c155aabe0c4865007acfdd0aba11d271506d, contribution=25, подавленные повторные вклады=[]. Score=25; thresholds: low=0..5, medium=6..29, high>=30. Critical override: applied=false; completeness=partial.",
    "limitations": [
      "Модель score является внутренней детерминированной эвристикой проекта, а не статистической моделью.",
      "Поле probability не рассчитывается и остаётся null.",
      "Оценка покрывает только текущий активный профиль анализаторов.",
      "Пробелы текущего активного профиля: synthetic_speech_analyzer.",
      "Не выполнены анализаторы: error=[synthetic_speech_analyzer]; timeout=[]; skipped=[].",
      "Ограничение полноты: status=partial; not_applicable=[]."
    ]
  },
  "recommendation": {
    "primary_action": "manual_review",
    "additional_actions": ["verify_source_via_independent_channel", "retry_analysis"],
    "text": "Анализ выполнен частично: рекомендуется ручная проверка, подтверждение источника по независимому каналу и повторный анализ.",
    "requires_manual_review": true
  },
  "cleanup": {
    "status": "completed",
    "original_file_deleted": true,
    "intermediate_files_deleted": true,
    "quarantine_used": false,
    "finished_at": "2026-07-24T14:36:17Z",
    "errors": []
  },
  "warnings": ["Анализ выполнен частично."],
  "errors": []
}
```

---

## 15. Репозиторий результатов

### 15.1. Логический интерфейс

```python
class ResultRepository(Protocol):
    def save(self, result: AnalysisResult) -> None: ...
    def get(self, analysis_id: str) -> AnalysisResult | None: ...
    def exists(self, analysis_id: str) -> bool: ...
    def list_recent(self, limit: int) -> list[AnalysisResultSummary]: ...
```

`ResultRepository` является репозиторием полного терминального `AnalysisResult`
на Stage 8. `Stage4TaskProcessor` вызывает его только косвенно через внедрённый
`ResultFinalizationService` после `FACT_READY`; внутрипроцессный `TaskRegistry` не
реализует и не заменяет этот интерфейс.

Первая реализация:

```text
JsonFileResultRepository
```

### 15.2. Краткое представление результата `AnalysisResultSummary`

`list_recent` возвращает минимальную содержательную проекцию валидного
`AnalysisResult`:

```python
class AnalysisResultSummary(BaseModel):
    analysis_id: str
    created_at: datetime
    updated_at: datetime
    status: AnalysisStatus
    media_type: MediaType | None
    final_risk_level: RiskLevel | None
    completeness_status: CompletenessStatus
```

Все семь полей обязательны. `media_type` и `final_risk_level` допускают `null`,
но не имеют значения по умолчанию. Неизвестные поля запрещены. Временные
отметки принимаются только как timezone-aware UTC и сериализуются с суффиксом
`Z`.

Правила формирования:

- `analysis_id = result.analysis_id`;
- `created_at = result.created_at`;
- `updated_at = result.updated_at`;
- `status = result.status`;
- для `ValidatedFileDescriptor` используется `media_type = result.file.media_type`;
- для `InputFileDescriptor` используется `media_type = null`;
- при `risk_assessment != null` используется
  `final_risk_level = result.risk_assessment.final_level`, иначе
  `final_risk_level = null`;
- `completeness_status = result.completeness.status`.

Тип медиа нельзя угадывать по имени, расширению или MIME. Риск и полнота не
рассчитываются повторно. Отсутствующий риск не заменяется на `low`, а `null` не
заменяется строкой `"unknown"`.

В summary не входят `schema_version`, `stage`, исходное имя файла, source и
external references, ошибки, findings, результаты и метрики анализаторов,
рекомендация, cleanup и другие поля полного результата.

### 15.3. Семантика `list_recent`

- `limit <= 0` отклоняется с `ValueError` до обращения к файловой системе;
- отсутствующий каталог результатов означает пустой список и не создаётся;
- рассматриваются только непосредственные дочерние обычные файлы без перехода
  по symlink/junction/иному detectable reparse;
- имя кандидата имеет точный lowercase-вид `<analysis_id>.json`, а
  `analysis_id` проходит те же проверки безопасного компонента пути, что и
  остальные операции repository;
- Windows reserved device names `CON`, `PRN`, `AUX`, `NUL`, `COM1..COM9` и
  `LPT1..LPT9` отклоняются регистронезависимо для итогового имени
  `<analysis_id>.json` на любой платформе;
- каталоги, symlink, временные файлы, `.JSON`, `.json.tmp`, неканонические JSON
  и вложенные файлы игнорируются;
- каждый кандидат читается как UTF-8 и полностью валидируется как
  `AnalysisResult` поддерживаемой версии;
- имя файла обязано быть равно `f"{payload.analysis_id}.json"`;
- invalid UTF-8/JSON, schema-invalid или domain-invalid payload,
  неподдерживаемая версия схемы и несовпадение ID пропускаются без placeholder,
  не расходуют limit и не мешают чтению остальных записей;
- повреждённые записи не удаляются, не исправляются и не раскрываются
  потребителю;
- невозможность перечислить существующий каталог или прочитать существующий
  обычный кандидат из-за `OSError` приводит к безопасному
  `ResultRepositoryError` без пути, имени записи, payload и исходного сообщения
  операционной системы;
- после фильтрации summary сортируются по `created_at` по убыванию, а при равном
  времени — по `analysis_id` лексикографически по возрастанию;
- `updated_at`, filesystem timestamps, processing timestamps и порядок обхода
  каталога не влияют на сортировку;
- limit применяется после полной фильтрации и сортировки;
- операция является read-only и не создаёт каталог, индекс или cache.

Адресное чтение также проверяет identity-инвариант:
`result.analysis_id == requested analysis_id`. Несовпадение считается
повреждённой записью, приводит к безопасному `CorruptedResultError` и не
изменяет файл.

### 15.4. Требования

- детерминированный канонический UTF-8 JSON: сортировка ключей, компактные
  разделители и запрет NaN/Infinity;
- атомарная запись через временный файл в том же каталоге, `flush`, `fsync` и
  `os.replace`, с удалением временного файла при сбое;
- полная повторная проверка схемы непосредственно на границе `save` до
  построения целевого пути, сериализации сохраняемых данных и любых операций с
  файловой системой; сохраняется именно повторно провалидированный результат;
- безопасный системный `analysis_id`, включая запрет обхода каталогов и
  зарезервированных имён Windows;
- существующая прямая символическая ссылка на целевой JSON отклоняется до записи
  временного файла;
- существующий result root обязан быть ordinary directory без symlink, junction
  или иного detectable reparse point; его непосредственная значимая lexical
  parent boundary также проверяется, а отсутствующий root создаётся с
  `mode=0o700` как stdlib best effort;
- адресные `get`/`exists` отклоняют safe typed `ResultRepositoryError` как
  suspicious root, так и symlink/junction/reparse/non-regular target; отсутствие
  безопасного root/target сохраняет прежнюю семантику `None`/`false`;
- созданный `.result-*.tmp`, result root и существующий destination повторно
  проверяются непосредственно перед `os.replace`; temp cleanup не удаляет
  suspicious residue;
- regular-file reads открываются после no-follow metadata check и до разбора
  payload сверяют descriptor identity с проверенным file object;
- отсутствие прямой записи из анализаторов;
- безопасное формирование пути;
- отсутствие исходного мультимедиа в результате;
- корректная обработка повреждённого JSON;
- `get`, `exists` и `list_recent` отображают `OSError` в безопасный
  `ResultRepositoryError` без пути, данных и исходного текста ОС;
- возможность позднее заменить реализацию без изменения ядра.

Ошибка удаления созданного `.result-*.tmp` не скрывается: в доступной безопасной
точке журналируется `cleanup_failed` с `phase=result_temp_cleanup` и
`code=result_temp_cleanup_failed`, без абсолютного пути. Этот secondary failure
не меняет основной persistence outcome и не запускает retry. Stage 9 Macro 1 не
вводит автоматическую startup-очистку таких файлов и не обещает crash recovery.
Безопасная ручная очистка допускается только после остановки runtime и
подтверждения его исключительного владения каталогом результатов: оператор
проверяет только непосредственные обычные файлы с точной формой
`.result-*.tmp`, исключает symlink/junction/reparse entries и удаляет каждый
явно проверенный residue отдельно. Массовый wildcard cleanup при старте запрещён.

Перед сохранением `ResultFinalizationService` применяет политику
`result.include_raw_metrics` к отделённой проекции результата: при `true`
сохраняются авторитетные `raw_metrics`, при `false` в сохраняемом и публичном
`AnalyzerResult` сохраняется пустой словарь. `Stage5TaskData` и его канонические
байты не изменяются.

`list_recent` может не выставляться во внешний API MVP, но интерфейс допускается для WebUI и будущей истории.

---

## 16. Контракт конфигурации

### 16.1. Общие правила

Корневая модель содержит:

```text
schema_version
server
access_channels
limits
allowed_formats
validation
temporary_storage
preprocessing
analyzers
risk_assessment
result
error_handling
logging
external_systems
```

Неизвестные поля должны вызывать ошибку или предупреждение согласно строгой политике Pydantic. Для MVP рекомендуется запрет неизвестных полей, чтобы опечатки не игнорировались.

`schema_version` и все перечисленные корневые секции обязательны. Вложенное
поле обязательно только при отсутствии у него `default` или `default_factory`.
Если для вложенного поля определено документированное безопасное значение по
умолчанию, его отсутствие означает применение этого значения.

### 16.2. Поля секций текущей схемы

Перечисленные ниже поля входят в текущую схему. Их обязательность определяется
правилом `default` / `default_factory` из раздела 16.1.

#### `server`

- `host`;
- `port`;
- `request_timeout_seconds`;
- `application_version`.

Значение по умолчанию берётся из installed distribution metadata
FakeDetector. Явно заданное значение остаётся допустимым override
и переносится в `processing.application_version` без изменения.

`request_timeout_seconds` является deadline только для HTTP body receive и
multipart parse mutation-запроса. Он начинается после обязательных transport
security guards и заканчивается до вызова application intake. Истечение
возвращает существующую безопасную семантику `400 invalid_multipart` без
регистрации, ID и result links. Это поле не ограничивает очередь, Stage 3,
analyzer, preprocessing, общее время выполнения анализа или сохранение результата;
для них действуют отдельные существующие processing/subprocess limits.

#### `access_channels.webui`

- `enabled`;
- `require_authentication`;
- `credentials_env_var`.

`credentials_env_var` содержит имя переменной окружения с единственной парой
`username:password` и соответствует ASCII-шаблону
`^[A-Z_][A-Z0-9_]*$`. Сама пара не хранится в YAML, модели конфигурации,
результате или журнале. Для включённого WebUI с
`require_authentication=true` отсутствующее или некорректное значение приводит
к безопасному отказу запуска до обслуживания HTTP-запросов.

#### `access_channels.api`

- `enabled`;
- `require_token`;
- `token_env_var`.

`token_env_var` содержит имя переменной окружения и соответствует ASCII-шаблону
`^[A-Z_][A-Z0-9_]*$`. Поле не содержит сам секрет. Наличие указанной переменной
окружения и получение её значения являются отдельной задачей рабочего runtime.
Для включённого API с `require_token=true` отсутствующий или пустой токен
приводит к безопасному отказу запуска. Проверка Bearer-токена использует
`secrets.compare_digest`; отсутствующий или неверный токен возвращает `401` с
`WWW-Authenticate: Bearer`.

#### `limits`

- `max_file_size_mb.image`;
- `max_file_size_mb.audio`;
- `max_file_size_mb.video`;
- `max_parallel_tasks.image`;
- `max_parallel_tasks.audio`;
- `max_parallel_tasks.video`;
- `processing_timeout_seconds`.

#### `allowed_formats`

Для каждого типа:

- `extensions`;
- `mime_types`.

Для MVP значения этой секции должны соответствовать нормативному allowlist из
раздела 6.3: image — `jpg`, `jpeg`, `png`, `webp`; audio — `wav`, `mp3`, `flac`,
`m4a`; video — `mp4`, `mov`, `avi`, `mkv`. MIME-набор должен оставаться
согласованным с той же матрицей. Это не делает конкретные числовые лимиты или
настройки будущих модулей архитектурными константами.

#### `validation`

- `check_extension`;
- `check_mime_type`;
- `check_file_signature`;
- `reject_if_type_mismatch`;
- `calculate_sha256`;
- `safe_decode`.

#### `temporary_storage`

- `root_path`;
- `ttl_minutes`;
- `cleanup_retries`;
- `quarantine_enabled`;
- `quarantine_ttl_hours`.

Эти существующие поля используются с точной семантикой cleanup attempts,
workspace/quarantine TTL и sweep из раздела 3.5; дополнительные config fields для
Stage 4 не вводятся.

#### `preprocessing`

Типизированные секции `image`, `audio`, `video` с параметрами, используемыми реально реализованными модулями.

Поле `image.normalize_for_analysis` сохранено в схеме со значением по умолчанию `true`
для совместимости.
Валидная конфигурация предобработки требует `true`: `false` отклоняется Pydantic при
проверке конфигурации, до предварительной обработки. Успешная подготовка изображения
всегда создаёт `normalized_image`, независимо от `image.extract_metadata`.

#### `analyzers`

- `defaults.timeout_seconds`;
- `defaults.continue_on_error`;
- `image.enabled`;
- `audio.enabled`;
- `video.enabled`;
- `settings` — словарь настроек по `analyzer_id`.

#### `risk_assessment`

- `model_id`;
- `model_version`;
- `thresholds`;
- `severity_scores`;
- `critical_override.enabled`;
- `critical_override.allowed_finding_types`;
- `completeness.minimum_for_assessment`.

Для Stage 7 v1 зафиксированы значения по умолчанию: `model_id=score_model_v1`,
`model_version=0.1.0`, `low_max=5`, `medium_max=29`, `weak=5`,
`significant=25`, `critical=25`, `minimum_for_assessment=0.5`,
`critical_override.enabled=false`, `allowed_finding_types=[]`.

Дипломный config выбирает `diploma_ensemble_v1@0.1.0` теми же полями;
его пороги определены в PROJECT §10.8. Новых config fields нет. Существующие
`severity_scores` остаются валидируемой частью схемы, но используются только
исторической политикой. Коэффициенты ансамбля задаёт внутренняя политика, не YAML.

`model_id` и `model_version` должны быть непустыми; `low_max < medium_max`;
`weak > 0`; `significant > weak`; значения `allowed_finding_types` непусты и
уникальны; `minimum_for_assessment` находится в диапазоне `0..1` включительно.
Эти значения являются версионируемой внутренней проектной политикой и не
заявляются статистически валидированной моделью.

#### `result`

- `directory`;
- `atomic_write`;
- `include_raw_metrics`;
- `store_original_name`.

Для MVP `atomic_write=true` и `store_original_name=true` являются обязательными:
`false` отклоняется Pydantic при валидации конфигурации. Альтернативный
неатомарный путь сохранения и скрытое либо пустое подстановочное исходное имя не
вводятся. `include_raw_metrics` является единственной переключаемой политикой:
`true` сохраняет авторитетные необработанные метрики в отделённом сохраняемом
результате, `false` очищает их только в публичной и сохраняемой проекции без
изменения состояния задачи.

#### `error_handling`

- `continue_if_analyzer_fails`;
- `mark_partial_on_analyzer_failure`;
- `hide_internal_error_details`.

В схеме `1.0` действующая политика требует
`error_handling.mark_partial_on_analyzer_failure=true`. Значение
`false` отклоняется при валидации конфигурации, поскольку альтернативная
семантика статуса не определена. Поле сохраняется без переработки контракта.

`hide_internal_error_details` допускает только `true` (значение по умолчанию).
`false` отклоняется при валидации: раскрытие внутренних исключений через API
или WebUI не поддерживается.

#### `logging`

- `level`;
- `jsonl_path`;
- `rotation_max_bytes`;
- `rotation_backup_count`.

#### `external_systems`

В MVP интеграции отсутствуют. Поле `enabled` допускает только `false`
(значение по умолчанию); `true` отклоняется при валидации.

Оба фиксированных поля сохраняются в схеме `1.0`. Генерируемая JSON Schema
описывает их через `const`; имена и значения по умолчанию не изменены.
Канонический JSON и `config_snapshot_id` ранее поддерживаемой конфигурации
с этими значениями остаются прежними; алгоритм снимка не меняется.

### 16.3. Пример минимальной конфигурации

Значения являются **EXAMPLE**, кроме `allowed_formats`, который для MVP обязан
соответствовать нормативному списку разрешённых значений раздела 6.3, и
зафиксированных значений Stage 7 v1 по умолчанию из раздела 16.2.

```yaml
schema_version: "1.0"

server:
  host: "127.0.0.1"
  port: 8080
  request_timeout_seconds: 600

access_channels:
  webui:
    enabled: true
    require_authentication: true
    credentials_env_var: "MEDIA_ANALYZER_WEBUI_CREDENTIALS"
  api:
    enabled: true
    require_token: true
    token_env_var: "MEDIA_ANALYZER_API_TOKEN"

limits:
  max_file_size_mb:
    image: 20
    audio: 50
    video: 200
  max_parallel_tasks:
    image: 4
    audio: 2
    video: 1
  processing_timeout_seconds: 600

allowed_formats:
  image:
    extensions: ["jpg", "jpeg", "png", "webp"]
    mime_types: ["image/jpeg", "image/png", "image/webp"]
  audio:
    extensions: ["wav", "mp3", "flac", "m4a"]
    mime_types: ["audio/wav", "audio/mpeg", "audio/flac", "audio/mp4"]
  video:
    extensions: ["mp4", "mov", "avi", "mkv"]
    mime_types: ["video/mp4", "video/quicktime", "video/x-msvideo", "video/x-matroska"]

validation:
  check_extension: true
  check_mime_type: true
  check_file_signature: true
  reject_if_type_mismatch: true
  calculate_sha256: true
  safe_decode: true

temporary_storage:
  root_path: "runtime/temp"
  ttl_minutes: 60
  cleanup_retries: 3
  quarantine_enabled: true
  quarantine_ttl_hours: 24

preprocessing:
  image:
    extract_metadata: true
    normalize_for_analysis: true
  audio:
    extract_metadata: true
    fragment_duration_seconds: 10
    build_spectrogram: true
  video:
    extract_metadata: true
    keyframe_interval_seconds: 2
    extract_audio_track: true

analyzers:
  defaults:
    timeout_seconds: 120
    continue_on_error: true
  image:
    enabled: []
  audio:
    enabled: []
  video:
    enabled: []
  settings: {}

risk_assessment:
  model_id: "score_model_v1"
  model_version: "0.1.0"
  thresholds:
    low_max: 5
    medium_max: 29
  severity_scores:
    weak: 5
    significant: 25
    critical: 25
  critical_override:
    enabled: false
    allowed_finding_types: []
  completeness:
    minimum_for_assessment: 0.5

result:
  directory: "runtime/results"
  atomic_write: true
  include_raw_metrics: false
  store_original_name: true

error_handling:
  continue_if_analyzer_fails: true
  mark_partial_on_analyzer_failure: true
  hide_internal_error_details: true

logging:
  level: "INFO"
  jsonl_path: "runtime/logs/application.jsonl"
  rotation_max_bytes: 10485760
  rotation_backup_count: 5

external_systems:
  enabled: false
```

---

## 17. Логические операции внешнего API

### 17.1. Независимые от HTTP операции

API должен обеспечивать логические операции:

1. передать файл на анализ;
2. получить идентификатор задачи;
3. получить статус задачи;
4. получить итоговый результат;
5. получить безопасную ошибку.

Операции отмены, удаления результата, повторного анализа и истории не входят в обязательный MVP.

Обе внешние границы вызывают один `AnalysisApplicationService`, который
использует один рабочий runtime, `FileIntakeService`, `TaskRegistry`,
`ResultFinalizationService` и `ResultRepository`. Для чтения статуса и результата
сначала проверяется текущее состояние `TaskRegistry` и только при отсутствии
задачи — `ResultRepository`. Поэтому уже записанный JSON не раскрывается, пока
текущая задача ещё находится в `PERSISTENCE`; `FINISHED` всегда означает
доступный сохранённый результат.

### 17.2. Модель выполнения API

Для MVP утверждён асинхронный профиль B с задачами. HTTP-граница реализована в
Stage 8 Macro 2.

#### Профиль A — синхронный

- один запрос загрузки;
- соединение ожидает завершения;
- ответ содержит итоговый `AnalysisResult`;
- проще реализовать;
- плохо подходит для долгого видео и тайм-аутов.

#### Профиль B — асинхронный, с задачами

- загрузка возвращает `analysis_id` и фактически полученные `status` и `stage`;
- клиент получает статус отдельным запросом;
- итоговый результат запрашивается после завершения;
- лучше соответствует очереди, аудио и видео;
- требует хранения промежуточного состояния и дополнительных маршрутов.

**Статус профиля B: FIXED.**

### 17.3. Утверждённый асинхронный HTTP-профиль

Для MVP утверждены и реализованы ровно три маршрута, описанные ниже. Их
контрактные HTTP-тесты принадлежат Stage 8 Macro 2.

#### Создать анализ

```http
POST /api/v1/analyses
Content-Type: multipart/form-data
Authorization: Bearer <token>
```

Поля multipart:

- `file` — обязательный файл;
- `source_context` — необязательная JSON-строка, валидируемая как `SourceContext`.

Структура строгая: `file` присутствует ровно один раз как file part,
`source_context` — не более одного раза, иные имена полей запрещены. Duplicate
`file`, duplicate `source_context`, unknown field и строковый part вместо
`UploadFile` для `file` возвращают `400 invalid_multipart`; отсутствующий `file`
сохраняет `400 file_missing`. Единственный `source_context`, переданный не как
строка, сохраняет существующую safe validation semantics `422
invalid_source_context`.

Успешный ответ:

```http
202 Accepted
```

```json
{
  "analysis_id": "01J3...",
  "status": "queued",
  "stage": "queued",
  "status_url": "/api/v1/analyses/01J3...",
  "result_url": "/api/v1/analyses/01J3.../result"
}
```

Временные метки статуса отражают только фактическое состояние задачи или
результата и не создаются адаптером как подстановочные значения.

Отсутствующий `source_context` преобразуется в
`SourceContext(channel=SourceChannel.API)`. Переданная строка обязана быть JSON-
объектом валидной модели `SourceContext` с `channel=api`; некорректный JSON даёт
`400`, объект с нарушением схемы или иным `channel` — `422`. Поля атрибуции не
участвуют в аутентификации, авторизации, доверии маршрутизации или построении
внутренних путей.

Bearer проверяется до чтения тела запроса. Только после успешной аутентификации
адаптер применяет early `Content-Length` optimization, потоковый actual-byte cap,
общий `server.request_timeout_seconds` deadline, Starlette multipart parser и
строгую проверку структуры, после чего извлекает `file` и `source_context`.
Parser получает только уже ограниченный stream; полный upload не собирается
через `request.body()`, file parts используют framework spool. Некорректное тело
или истечение receive/parse deadline возвращает `400 invalid_multipart` в модели
`APIErrorResponse`; private parser detail наружу не выходит. Превышение global
body cap возвращает `413 file_too_large` до Stage 3 с тем же безопасным envelope,
но без `analysis_id`, `status_url` и `result_url`.

Принятый `Stage3Accepted` возвращает `202`. Успешно сохранённый
`Stage3Terminal` использует смешанную семантику `413`/`415`/`422`/`500` и только
после успешного `save()` может включать `analysis_id`, `status_url` и
`result_url`. `PreRegistrationError` даёт безопасный `500` без ID и ссылок.
Только `ResultFinalizationError` при сохранении `Stage3Terminal` даёт безопасный
`503` с `result_write_failed`, без ID, ссылок, состояния повторной попытки или
обещания восстановления. Неожиданное исключение часов, сборки либо доменной
валидации до сохранения даёт безопасный `500` с `internal_error` без раскрытия
подробностей и без результата или ссылок.

#### Получить статус

```http
GET /api/v1/analyses/{analysis_id}
Authorization: Bearer <token>
```

```json
{
  "analysis_id": "01J3...",
  "status": "running",
  "stage": "analysis",
  "created_at": "2026-07-24T14:35:22Z",
  "queued_at": "2026-07-24T14:35:22Z",
  "started_at": "2026-07-24T14:35:23Z",
  "finished_at": null,
  "result_available": false,
  "errors": []
}
```

Все временные метки фактические и допускают отсутствие, кроме `created_at`;
искусственный `updated_at` отсутствует. Текущее состояние `PERSISTENCE` с
`result_write_failed` возвращает `200`, `result_available=false` и сохранённую
безопасную ошибку.

#### Получить результат

```http
GET /api/v1/analyses/{analysis_id}/result
Authorization: Bearer <token>
```

- `200 OK` — терминальный результат существует;
- `202 Accepted` — анализ ещё выполняется;
- `404 Not Found` — неизвестный идентификатор.
- `503 Service Unavailable` — текущая задача находится в `PERSISTENCE` после
  `result_write_failed`;
- `500 Internal Server Error` — репозиторий недоступен для чтения или повреждён
  либо нарушен внутренний инвариант `FINISHED → сохранённый результат`.

После перезапуска сохранённый терминальный результат доступен из
`ResultRepository`; потерянный идентификатор незавершённой задачи без результата
становится неизвестным и возвращает `404`.

### 17.4. Синхронный HTTP-профиль

Профиль A не выбран и не входит в MVP.

```http
POST /api/v1/analyze
Content-Type: multipart/form-data
Authorization: Bearer <token>
```

- `200 OK` — полный итоговый результат;
- `4xx` — отклонение запроса/файла;
- `5xx` — системный сбой.

### 17.5. Общие HTTP-коды

| Код | Применение |
|---:|---|
| `200` | Результат или статус успешно получен |
| `202` | Задача принята или ещё выполняется |
| `400` | Некорректный запрос, включая receive/parse deadline multipart body |
| `401` | Требуется аутентификация |
| `403` | Доступ запрещён |
| `404` | Анализ не найден |
| `413` | Полный transport body либо определённый Stage 3 media file превышает свой лимит |
| `415` | Формат/тип не поддерживается |
| `422` | Структура параметров не прошла валидацию |
| `429` | Превышено ограничение запросов, если оно включено |
| `500` | Внутренняя ошибка |
| `503` | Сервис временно не способен принять задачу |

При смешанной семантике HTTP-ответов для отклонения зарегистрированный
терминальный результат Stage 3 может вернуть HTTP `4xx` вместе с `analysis_id` и
ссылками только после успешного сохранения канонического `AnalysisResult`. При
ошибке сохранения ссылки и утверждение о доступном результате запрещены.

### 17.6. HTTP-ошибка

```json
{
  "error": {
    "code": "file_too_large",
    "category": "resource_limit",
    "message": "Размер файла превышает допустимый предел.",
    "retryable": false,
    "field": "file",
    "analyzer_id": null,
    "safe_details": {
      "max_size_bytes": 20971520
    }
  },
  "request_id": "req_..."
}
```

---

## 18. Контракт WebUI

Stage 8 Macro 2 использует формируемый на сервере HTML на Jinja2 без SPA и
сеанса на основе cookie. Все HTML-маршруты защищены HTTP Basic, если
`require_authentication=true`; учётные данные читаются только из переменной
окружения, а `username` и `password` сравниваются через
`secrets.compare_digest`. Ответ `401` содержит
`WWW-Authenticate: Basic realm="FakeDetector"`. Отсутствующее, неверное или
некорректно закодированное значение HTTP Basic преобразуется в одну безопасную
серверную страницу `401` без подробностей обработчика. HTML-маршруты исключены
из OpenAPI, а отключённый WebUI не регистрирует маршруты или статические ресурсы.

За пределами локального интерфейса HTTP Basic разрешён только за HTTPS и обратным
прокси; слой TLS не принадлежит Macro 2.

### 18.1. Минимальный пользовательский поток

1. Пользователь проходит предусмотренную аутентификацию.
2. Открывает форму загрузки.
3. Выбирает один поддерживаемый файл.
4. Видит ограничения до отправки.
5. Отправляет файл.
6. Получает статус обработки.
7. Видит итоговый результат или безопасную ошибку.

Маршруты MVP:

```text
GET  /
POST /analyses
GET  /analyses/{analysis_id}
GET  /analyses/{analysis_id}/result
```

### 18.2. Минимальная форма

- одно поле файла;
- кнопка запуска;
- сведения о допустимых типах и размерах;
- защита от повторной отправки во время загрузки путём блокировки кнопки после
  фактического события отправки формы;
- строгая проверка совпадения источника по `Origin` либо `Referer` для
  `POST /analyses`;
- отсутствие пути локального файла в логах.

Совпадение источника означает точное совпадение схемы, хоста и эффективного порта
с источником текущего запроса. Запрос с другого источника, некорректный источник,
`Origin: null` и запрос без достаточного `Origin`/`Referer` отклоняются безопасной
страницей `403`. Cookie, сеанс и CSRF-токен не вводятся.

На `POST /analyses` HTTP Basic завершается до входа в обработчик, затем
проверяется совпадение источника и только после этого выполняются bounded receive,
multipart parse и строгая проверка формы. Допустим ровно один file part `file`;
duplicate, unknown, missing или строковый `file` получают branded безопасную
HTML-страницу `400`. Истечение receive/parse deadline использует ту же страницу
`400 invalid_multipart`; превышение global body cap — branded `413
file_too_large`. Ни один такой transport outcome не регистрирует анализ.

### 18.3. Страница результата

Отображает ту же модель `AnalysisResult`, не вычисляя риск повторно:

- статус;
- тип и безопасное имя файла;
- уровень риска или отсутствие оценки;
- полноту;
- основные признаки;
- ограничения и ошибки;
- рекомендацию;
- предупреждение об отсутствии окончательной экспертизы;
- фактический статус очистки без раскрытия внутренних путей.

Рядом со сводкой полноты и риска постоянно видно пояснение: полнота относится
к выполнению применимых анализаторов настроенного плана; `complete` не означает
проверку всех способов манипуляции и не гарантирует достаточность
криминалистических свидетельств. LOW или `score=0` не подтверждают подлинность
или безопасность. Отсутствующие, недостаточные и недоступные свидетельства
не трактуются как отрицательный результат проверки на манипуляцию.
Пояснение общее: достаточность свидетельств не выводится из нуля, отсутствия
Findings или `status=completed`; новая модель достаточности не вводится.

Ожидающий статус по умолчанию обновляется каждые 2 секунды через `<meta refresh>`
без JavaScript; предусмотрена явная пауза представления по §18.4. Готовый статус
перенаправляет `303` на страницу результата; запрос ещё не готового результата
возвращает ту же страницу статуса с `202`. Неизвестный ID возвращает `404`, а
ошибка сохранения принятой задачи — `503`. WebUI отображает только поля
сохранённого `AnalysisResult` и не пересчитывает `Finding`,
`AnalysisCompleteness`, `RiskAssessment` или `Recommendation`.

### 18.4. Язык и управление обновлением представления

На существующих HTML-маршрутах ровно один query-параметр `lang` со значением
`ru` или `en` выбирает язык интерфейса. Отсутствующее, пустое, повторяющееся
или любое другое значение детерминированно означает `ru`; `Accept-Language`
не переопределяет начальный русский интерфейс. Значение не становится полем
domain/API schema или конфигурации. Канонические enums, JSON keys, идентичности
моделей и анализаторов и числовые оценки не локализуются и не меняются.
Сохранённый свободный текст не переводится и сопровождается видимым пояснением.

Выбранный язык переносится в action формы, принятый `303`, ссылки состояния,
переход к готовому результату, refresh ожидающего `202` и безопасную внутреннюю
навигацию. Для `202` целью обновления остаётся URL результата; для страницы
статуса — URL статуса. Только разрешённые параметры и известные маршруты
используются при построении ссылок; произвольные query strings и внешние URL
не копируются. GET-ошибки сохраняют переключение того же маршрута; на ошибке
POST переключатель явно ведёт на GET загрузки в выбранном языке и не повторяет
POST. Форма по-прежнему содержит только один file part `file`, без hidden fields.
Новых маршрутов, cookie и сессий нет; отключённый WebUI не получает поверхностей.

На status/result GET ровно один `refresh=off` отключает meta-refresh.
Отсутствующее, повторяющееся, пустое или иное значение оставляет обновление
включённым. Ручное обновление и переключение языка сохраняют паузу, ссылка
возобновления удаляет флаг; переход `303` к результату также может его сохранять.
Ссылка новой загрузки удаляет флаг. Пауза не отменяет и не останавливает backend
анализ. HTTP Basic, challenge `401`, same-origin guards, multipart limits и
deadline, остальные HTTP-коды и JSON API сохраняют прежнюю семантику.

---

## 19. Контракт технического журнала

### 19.1. Базовое событие

```json
{
  "timestamp": "2026-07-24T14:35:42Z",
  "level": "INFO",
  "event": "analyzer_finished",
  "analysis_id": "01J3...",
  "module": "analyzer_manager",
  "analyzer_id": "metadata_analyzer",
  "duration_ms": 81,
  "status": "completed",
  "message": "Analyzer completed."
}
```

Каждая строка является самостоятельным валидным JSON object. Базовые поля:

```text
timestamp
level
logger
module
event
message
```

`message` выбирается только из статического текста канонического `event` и не
строится из exception message/repr или пользовательского ввода. Разрешённые
structured fields:

```text
analysis_id
request_id
phase
code
error_type
status
stage
analyzer_id
duration_ms
schema_version
host
port
```

`schema_version`, `host` и `port` относятся к уже существующим startup events.
Formatter валидирует форму разрешённых значений и пропускает отсутствующие или
небезопасные значения. Любой иной `extra` не сериализуется автоматически.
Запрещены raw exception/traceback, `Authorization`, Bearer/Basic credentials,
значения secrets из environment, полный `SourceContext`, raw headers,
произвольный `original_name`, абсолютные temporary/workspace paths и иной
user-controlled payload без отдельного sanitization contract.

### 19.2. Канонические события MVP

```text
application_starting
configuration_loaded
analysis_registered
validation_started
validation_rejected
validation_completed
preprocessing_started
preprocessing_completed
analyzer_started
analyzer_finished
analyzer_failed
risk_assessment_completed
cleanup_started
cleanup_completed
cleanup_failed
result_saved
result_persistence_failed
ownership_handoff_completed
validation_failed
api_error
analysis_completed
analysis_partial
analysis_failed
```

Официальное имя стартового события — `application_starting`. Оно записывается
после успешных загрузки конфигурации, подготовки runtime, настройки
журналирования и создания FastAPI-приложения, непосредственно перед передачей
управления `uvicorn.run()`. Событие означает начало серверного запуска, но не
подтверждает привязку Uvicorn к порту или готовность приложения принимать
HTTP-запросы. HTTP readiness проверяется отдельно через `GET /health`.

До создания или повторного использования JSONL handler log directory обязан
быть ordinary non-reparse directory, а существующий canonical log target —
ordinary non-reparse regular file. Новый каталог создаётся с `mode=0o700` как
stdlib best effort; открытый handler descriptor сверяется с проверенным target.
Нарушение является безопасным `RuntimeSetupError`/`LoggingSetupError` без пути и
raw OS details.

Фактически обязательные diagnostic boundaries Macro 1:

- `analysis_registered` после появления известной identity;
- `validation_failed` для internal Stage 3 failure;
- `ownership_handoff_completed` только после успешного Stage 4 receiver commit;
- `cleanup_failed` для cleanup/recovery issue, включая безопасную диагностику
  residue временного result-файла;
- `result_persistence_failed` при неуспешном `save()`;
- `analysis_completed`, `analysis_partial` или `analysis_failed` только после
  успешного сохранения и публикации `FINISHED`; для terminal Stage 3 rejection
  используется утверждённое `validation_rejected` со `stage=finished`;
- `api_error` для безопасного HTTP error envelope.

Контрактно значимый порядок для принятой задачи:

```text
cleanup_completed | cleanup_failed
→ result_saved
→ analysis_completed | analysis_partial | analysis_failed
```

`result_saved` появляется только после успешного `ResultRepository.save()`, а
terminal analysis event — после публикации `FINISHED`. При ошибке `save()`
журналируется `result_persistence_failed`; ложные `result_saved` и terminal
analysis event запрещены.

`request_id` является только adapter/diagnostic correlation. Для каждого HTTP
error значение `request_id` в response envelope обязано совпадать со значением в
соответствующем `api_error`; оно не добавляется в `AnalysisResult`,
`SourceContext`, task identity или success response.

Diagnostic logging является secondary side effect. Ошибка formatter, emit,
rotation или handler не повторяет анализ, cleanup или persistence, не меняет
primary `completed`/`partial`/`failed`/`rejected`, не создаёт retry и не изменяет
безопасный пользовательский ответ.

События не являются пользовательским аудитом действий и не заменяют отдельную модель аудита, если она понадобится позднее.

---

## 20. Контрактные тесты

Обязательные группы:

1. сериализация и десериализация каждой модели;
2. запрет неизвестных значений enum;
3. проверка обязательных полей;
4. отклонение отрицательных размеров и длительностей;
5. проверка временных интервалов `start <= end`;
6. проверка нормализованных координат `0..1`;
7. запрет probability без probability_method;
8. запрет critical override без finding IDs;
9. запрет `low` при `completeness=insufficient`;
10. терминальные правила `completed/partial/rejected/failed`;
11. атомарность репозитория;
12. безопасная структура ошибок;
13. конфигурация с неизвестным полем;
14. отсутствие секретов в сериализованном результате;
15. совместимость результатов текущей минорной версии.

---

## 21. Управление изменениями контракта

Перед изменением поля или интерфейса необходимо:

1. определить владельца области;
2. проверить влияние на `PROJECT.md` и `ROADMAP.md`;
3. определить обратную совместимость;
4. изменить модели и тесты;
5. обновить примеры;
6. при необходимости повысить `schema_version`;
7. записать принятое изменение в `CHANGELOG.md`.

Запрещено:

- менять смысл поля без версии;
- использовать одно поле для двух разных понятий;
- переименовывать перечисления только ради косметики после появления потребителей;
- оставлять код и документацию с разными enum;
- добавлять обязательное поле без миграционного решения.

---

## 22. Открытые контрактные решения

До соответствующих этапов разработки требуют подтверждения:

1. срок жизни и управление API-токенами после MVP;
2. будущие расширения зафиксированного рабочего профиля анализаторов;
3. будущая статистическая калибровка `probability` и следующие версии модели
   `score`;
4. будущие расширения пустого доверенного рабочего каталога critical-правил
   Profile B;
5. итоговая JSON Schema как отдельный машинный файл;
6. срок хранения результатов;
7. операции отмены, удаления и повторного анализа;
8. история анализов и пагинация;
9. интеграционные события SIEM/DLP/SOAR;
10. политика передачи персональных данных источника.

ИИ-агент обязан остановиться на границе открытого решения, предложить варианты и не выдавать предположение за утверждённый контракт.

---

## 23. Краткая карта контрактов

```text
WebUI / API
→ InputFileDescriptor + SourceContext
→ temporary owned source
→ ValidationResult
→ Stage3Outcome
  | accepted: Stage3Accepted + opaque owned-source handoff
  | → AnalysisContext → PreparedMedia → AnalyzerRequest → AnalyzerResult[]
  | → Finding[] → AnalysisCompleteness → RiskAssessment → Recommendation
  | → фактическая очистка → FACT_READY → TerminalTaskFacts
  | → терминальная временная метка → AnalysisResult → PERSISTENCE
  | → ResultRepository.save() → CleanupResult + FINISHED
  |
  | rejected / failed: Stage3Terminal + фактический результат очистки до передачи владения
  | → AnalysisResultAssembler → ResultFinalizationService
  | → ResultRepository.save()
```

Ключевые запреты:

- `AnalyzerResult.score` не равен общей вероятности;
- `FindingSeverity` не равна `RiskLevel`;
- отклонённый файл не получает риск;
- неполный анализ не маскируется как полноценный;
- внутренний путь не выходит наружу;
- результат и журнал являются разными контрактами.
