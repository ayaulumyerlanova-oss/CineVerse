-- 01. Каталог
SELECT * FROM movies ORDER BY release_year DESC;
-- 02. Фильмы с 2010 года
SELECT title,release_year FROM movies WHERE release_year>=2010;
-- 03. Поиск по названию
SELECT title FROM movies WHERE title ILIKE '%марс%';
-- 04. Количество фильмов
SELECT count(*) AS movies FROM movies;
-- 05. Средняя продолжительность
SELECT round(avg(duration),1) AS avg_duration FROM movies;
-- 06. Фильмы и жанры (JOIN)
SELECT m.title,g.name AS genre FROM movies m JOIN movie_genres mg ON m.id=mg.movie_id JOIN genres g ON g.id=mg.genre_id;
-- 07. Количество фильмов по жанрам
SELECT g.name,count(mg.movie_id) AS movies FROM genres g LEFT JOIN movie_genres mg ON mg.genre_id=g.id GROUP BY g.id,g.name ORDER BY movies DESC;
-- 08. Актёры в фильмах
SELECT m.title,a.name,mc.character_name FROM movie_cast mc JOIN movies m ON m.id=mc.movie_id JOIN actors a ON a.id=mc.actor_id;
-- 09. Количество ролей у каждого актёра
SELECT a.name,count(mc.movie_id) AS roles FROM actors a LEFT JOIN movie_cast mc ON mc.actor_id=a.id GROUP BY a.id,a.name;
-- 10. Рейтинг фильмов через VIEW
SELECT * FROM movie_stats ORDER BY rating DESC;
-- 11. Пользователи и отзывы
SELECT u.name,m.title,r.rating,r.comment FROM reviews r JOIN users u ON u.id=r.user_id JOIN movies m ON m.id=r.movie_id;
-- 12. Количество отзывов по фильмам
SELECT m.title,count(r.user_id) AS reviews FROM movies m LEFT JOIN reviews r ON r.movie_id=m.id GROUP BY m.id,m.title;
-- 13. Избранное пользователей
SELECT u.name,m.title FROM favorites f JOIN users u ON u.id=f.user_id JOIN movies m ON m.id=f.movie_id;
-- 14. История просмотров
SELECT u.name,m.title,h.position,h.watched_at FROM watch_history h JOIN users u ON u.id=h.user_id JOIN movies m ON m.id=h.movie_id ORDER BY h.watched_at DESC;
-- 15. Фильмы без отзывов (NOT EXISTS)
SELECT m.title FROM movies m WHERE NOT EXISTS(SELECT 1 FROM reviews r WHERE r.movie_id=m.id);
-- 16. Фильмы длиннее среднего (подзапрос)
SELECT title,duration FROM movies WHERE duration>(SELECT avg(duration) FROM movies);
-- 17. Жанры с несколькими фильмами (HAVING)
SELECT g.name,count(*) AS movies FROM genres g JOIN movie_genres mg ON mg.genre_id=g.id GROUP BY g.id,g.name HAVING count(*)>1;
-- 18. Функция подсчёта зрителей
SELECT title,movie_watchers(id) AS viewers FROM movies ORDER BY viewers DESC;
-- 19. Рейтинг по длительности (оконная функция)
SELECT title,duration,dense_rank() OVER(ORDER BY duration DESC) AS rank FROM movies;
-- 20. Количество фильмов по годам (CTE)
WITH yearly AS (SELECT release_year,count(*) AS total FROM movies GROUP BY release_year) SELECT * FROM yearly ORDER BY release_year;
