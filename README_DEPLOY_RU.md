# TaskFlow Sakura Web

Статическая браузерная демонстрация TaskFlow Sakura.

## Публикация через GitHub Pages

1. Распакуйте архив в корень локального репозитория `TaskFlow_Sakura`.
2. В корне репозитория должна появиться папка `docs`, а внутри неё `index.html`.
3. Выполните:
   ```powershell
   git add docs
   git commit -m "Add TaskFlow Sakura web demo"
   git push
   ```
4. На GitHub откройте Settings → Pages.
5. В разделе Build and deployment выберите Deploy from a branch.
6. Branch: `main`, Folder: `/docs`, затем Save.
7. Подождите завершения публикации в Actions. Ссылка будет вида:
   `https://violettarabkova285-wq.github.io/TaskFlow_Sakura/`

Данные демонстрации сохраняются в localStorage текущего браузера. Они не синхронизируются между разными устройствами. Экспорт/импорт JSON доступен в разделе «Настройки и данные».
