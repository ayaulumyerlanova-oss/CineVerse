from pathlib import Path
import secrets
from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from psycopg.errors import UniqueViolation
from db import query
from security import hash_password, verify, digest
app=FastAPI(title='CineVerse API')
class Credentials(BaseModel):
    email: str=Field(min_length=3,max_length=254)
    password: str=Field(min_length=8,max_length=128)
class Register(Credentials):
    name: str=Field(min_length=1,max_length=80)
class Review(BaseModel):
    rating: int=Field(ge=1,le=5)
    comment: str=Field(max_length=1000)
class Watch(BaseModel):
    position: int=Field(ge=0,le=86400)
class Movie(BaseModel):
    title: str=Field(min_length=1,max_length=150)
    description: str=Field(min_length=1,max_length=2000)
    release_year: int=Field(ge=1900,le=2100)
    duration: int=Field(ge=1,le=1000)
def user(authorization: str=Header(default='')):
    if not authorization.startswith('Bearer '): raise HTTPException(401,'Войдите в аккаунт')
    u=query('SELECT u.id,u.name,u.email,u.role FROM users u JOIN sessions s ON s.user_id=u.id WHERE s.token_hash=%s AND s.expires_at>now()', (digest(authorization[7:]),),True)
    if not u: raise HTTPException(401,'Сессия истекла')
    return u
def admin(u=Depends(user)):
    if u['role']!='admin': raise HTTPException(403,'Только администратор')
    return u
def session(uid):
    token=secrets.token_urlsafe(32)
    query('INSERT INTO sessions(token_hash,user_id) VALUES(%s,%s)',(digest(token),uid))
    return {'token':token}
def movie_exists(mid):
    if not query('SELECT id FROM movies WHERE id=%s',(mid,),True): raise HTTPException(404,'Фильм не найден')
@app.get('/api/health')
def health(): return {'status':'ok','database':query('SELECT current_database() AS name',one=True)['name']}
@app.post('/api/register',status_code=201)
def register(b:Register):
    email=b.email.strip().lower(); name=b.name.strip()
    if '@' not in email or not name: raise HTTPException(400,'Проверьте имя и email')
    try: u=query('INSERT INTO users(name,email,password_hash) VALUES(%s,%s,%s) RETURNING id',(name,email,hash_password(b.password)),True)
    except UniqueViolation: raise HTTPException(409,'Email уже зарегистрирован')
    return session(u['id'])
@app.post('/api/login')
def login(b:Credentials):
    u=query('SELECT * FROM users WHERE email=%s',(b.email.strip().lower(),),True)
    if not u or not verify(b.password,u['password_hash']): raise HTTPException(401,'Неверный email или пароль')
    return session(u['id'])
@app.post('/api/logout')
def logout(authorization:str=Header(default=''),u=Depends(user)):
    query('DELETE FROM sessions WHERE token_hash=%s',(digest(authorization[7:]),)); return {'ok':True}
@app.get('/api/me')
def me(u=Depends(user)): return u
BASE="""SELECT m.*,s.rating,s.reviews,coalesce((SELECT string_agg(g.name,', ' ORDER BY g.name) FROM movie_genres mg JOIN genres g ON g.id=mg.genre_id WHERE mg.movie_id=m.id),'') AS genres FROM movies m JOIN movie_stats s ON s.id=m.id"""
@app.get('/api/movies')
def movies(q:str='',genre:int=0):
    return query(BASE+" WHERE (m.title ILIKE %s OR m.description ILIKE %s OR coalesce(m.original_title, '') ILIKE %s) AND (%s=0 OR EXISTS(SELECT 1 FROM movie_genres WHERE movie_id=m.id AND genre_id=%s)) ORDER BY m.release_year DESC,m.id",('%'+q+'%','%'+q+'%','%'+q+'%',genre,genre))
@app.get('/api/genres')
def genres(): return query('SELECT * FROM genres ORDER BY name')
@app.get('/api/movies/{mid}')
def detail(mid:int):
    m=query(BASE+' WHERE m.id=%s',(mid,),True)
    if not m: raise HTTPException(404,'Фильм не найден')
    m['actors']=query('SELECT a.name,mc.character_name FROM movie_cast mc JOIN actors a ON a.id=mc.actor_id WHERE mc.movie_id=%s',(mid,))
    m['comments']=query('SELECT u.name,r.rating,r.comment FROM reviews r JOIN users u ON u.id=r.user_id WHERE movie_id=%s ORDER BY r.created_at DESC',(mid,)); return m
@app.get('/api/favorites')
def favorites(u=Depends(user)): return query(BASE+' JOIN favorites f ON f.movie_id=m.id WHERE f.user_id=%s ORDER BY f.created_at DESC',(u['id'],))
@app.post('/api/favorites/{mid}')
def favorite(mid:int,u=Depends(user)):
    movie_exists(mid); query('INSERT INTO favorites(user_id,movie_id) VALUES(%s,%s) ON CONFLICT DO NOTHING',(u['id'],mid)); return {'ok':True}
@app.delete('/api/favorites/{mid}')
def unfavorite(mid:int,u=Depends(user)):
    query('DELETE FROM favorites WHERE user_id=%s AND movie_id=%s',(u['id'],mid)); return {'ok':True}
@app.post('/api/movies/{mid}/review')
def review(mid:int,b:Review,u=Depends(user)):
    movie_exists(mid); query('INSERT INTO reviews(user_id,movie_id,rating,comment) VALUES(%s,%s,%s,%s) ON CONFLICT(user_id,movie_id) DO UPDATE SET rating=excluded.rating,comment=excluded.comment,created_at=now()',(u['id'],mid,b.rating,b.comment)); return {'ok':True}
@app.get('/api/history')
def history(u=Depends(user)): return query(BASE+' JOIN watch_history h ON h.movie_id=m.id WHERE h.user_id=%s ORDER BY h.watched_at DESC',(u['id'],))
@app.post('/api/history/{mid}')
def watch(mid:int,b:Watch,u=Depends(user)):
    movie_exists(mid); query('INSERT INTO watch_history(user_id,movie_id,position) VALUES(%s,%s,%s) ON CONFLICT(user_id,movie_id) DO UPDATE SET position=excluded.position',(u['id'],mid,b.position)); return {'ok':True}
@app.get('/api/admin/stats')
def stats(u=Depends(admin)):
    return query('SELECT (SELECT count(*) FROM users) AS users,(SELECT count(*) FROM movies) AS movies,(SELECT count(*) FROM reviews) AS reviews,(SELECT count(*) FROM watch_history) AS views',one=True)
@app.post('/api/admin/movies')
def create_movie(b:Movie,u=Depends(admin)):
    return query('INSERT INTO movies(title,description,release_year,duration) VALUES(%s,%s,%s,%s) RETURNING id',(b.title,b.description,b.release_year,b.duration),True)
@app.delete('/api/admin/movies/{mid}')
def delete_movie(mid:int,u=Depends(admin)):
    query('DELETE FROM movies WHERE id=%s',(mid,)); return {'ok':True}
app.mount('/',StaticFiles(directory=Path(__file__).parent/'static',html=True),name='site')
