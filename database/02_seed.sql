-- Каталог заполняется скриптом 04_real_movies.sql.
INSERT INTO genres(name) VALUES ('Фантастика'),('Драма'),('Приключения'),('Детектив'),('Комедия'),('Документальный') ON CONFLICT DO NOTHING;
