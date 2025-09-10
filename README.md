## pusto studio test

решение в файлах:
`pusto_test/models.py`
`pusto_test/views.py`
`pusto_test/util.py`

в `manage.py shell` можно выполнить
```
from pusto_test import util
util.load_test_data(100_000)
```
для генерации тестовых данных для задания 2

csv можно скачать на `/api/players.csv`
при запуске доступен swagger на `/api/docs/`
