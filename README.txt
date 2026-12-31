ПРОЕКТ: АНИМИРОВАННЫЙ БУКЕТ + PYTHON + GITHUB PAGES

Что находится в проекте:
- bouquet_bloom.py — исходный Python-код, который рисует кадры и собирает MP4 через FFmpeg.
- index.html — страница, которая показывает сгенерированное видео.
- requirements.txt — Python-библиотеки.
- .github/workflows/deploy.yml — GitHub Actions: автоматически запускает Python,
  создаёт bouquet_bloom.mp4 и публикует сайт в GitHub Pages.

КАК ЗАПУСТИТЬ НА GITHUB:
1. Распакуй архив.
2. Загрузи ВСЕ файлы и папку .github в корень своего репозитория.
   Важно: .github/workflows/deploy.yml тоже должен попасть в репозиторий.
3. В репозитории открой Settings -> Pages.
4. В разделе Build and deployment в поле Source выбери GitHub Actions.
5. Перейди во вкладку Actions. Если workflow ещё не запустился, открой
   "Build video and publish site" и нажми Run workflow.
6. Дождись зелёной галочки у workflow. В логе появится адрес GitHub Pages.

ВАЖНО:
- GitHub Pages сам по себе Python не запускает. Это делает GitHub Actions.
- После каждого Push в ветку main workflow заново запускает Python,
  создаёт MP4 и публикует обновлённый сайт.
- Не загружай ZIP как единственный файл в репозиторий: сначала распакуй его
  и загрузи содержимое архива.
